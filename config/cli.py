"""Local editor and deterministic file generation. Python 3.9+, standard library only."""
import argparse
import difflib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import secrets
import sys
from tempfile import NamedTemporaryFile
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import model


ROOT = Path(__file__).resolve().parents[1]
SETTINGS = "config/settings.json"
STATIC = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
          "/app.js": ("app.js", "text/javascript")}


class Conflict(Exception):
    pass


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON fields")
    return result


def read(path):
    target = ROOT / path
    if target.resolve() != target:
        raise ValueError(f"Refusing to follow a symlink: {path}")
    return target.read_text(encoding="utf-8") if target.exists() else None


def revision(files):
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def changes(before, after):
    return "".join(
        line for path, text in after.items()
        for line in difflib.unified_diff((before[path] or "").splitlines(True), text.splitlines(True),
                                         fromfile="a/" + path, tofile="b/" + path)
    )


def stage(path, content):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", encoding="utf-8", dir=target.parent, delete=False) as f:
        try:
            f.write(content)
            f.flush()
            os.fchmod(f.fileno(), (target.stat().st_mode & 0o777) if target.exists() else 0o644)
        except BaseException:
            os.unlink(f.name)
            raise
    return Path(f.name)


def replace_files(before, after):
    # Stage all writes first, then replace each managed file atomically.
    staged = {}
    installed = []
    try:
        for path, content in after.items():
            if content != before[path]:
                staged[path] = stage(path, content)
        if any(read(p) != value for p, value in before.items()):
            raise Conflict("編集中にファイルが変更されました。再読み込みしてください。")
        for path, tmp in staged.items():
            os.replace(tmp, ROOT / path)
            installed.append(path)
    except BaseException:
        for path in reversed(installed):
            if before[path] is None:
                (ROOT / path).unlink()
            else:
                os.replace(stage(path, before[path]), ROOT / path)
        raise
    finally:
        for tmp in staged.values():
            tmp.unlink(missing_ok=True)


def process(action, request=None):
    # An advisory lock also serializes edits from multiple CLI sessions on the same checkout.
    with open(__file__, "rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        source = read(SETTINGS)
        if source is None:
            raise ValueError(f"Missing {SETTINGS}")
        current = json.loads(source, object_pairs_hook=unique_object)
        warnings = model.validate(current)
        outputs = model.render(current)
        before = {SETTINGS: source, **{p: read(p) for p in outputs}}
        rev = revision(before)
        if action == "config":
            return dict(settings=current, revision=rev, warnings=warnings,
                        presets=json.loads(read("config/palettes.json")))
        if action in ("preview", "save"):
            model.exact_fields(request, ["revision", "settings"], "request")
            if request["revision"] != rev:
                raise Conflict("別の編集が保存されています。再読み込みしてください。")
            settings = request["settings"]
            warnings = model.validate(settings)
            # Restore the on-disk key order, independent of the browser's JSON serializer.
            settings = {k: {name: settings[k][name] for name in current[k]} for k in current}
            source = json.dumps(settings, indent=2) + "\n"
            outputs = model.render(settings)
        after = {SETTINGS: source, **outputs}
        diff = changes(before, after)
        if action in ("generate", "save") and diff:
            replace_files(before, after)
            rev = revision(after)
        return dict(revision=rev, warnings=warnings, diff=diff)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, payload, mime="application/json"):
        data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; "
                         "style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' data:; "
                         "frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(data)

    def handle_request(self):
        host = f"127.0.0.1:{self.server.server_port}"
        if self.headers.get("Host") != host:
            return self.reply(403, {"error": "Invalid host"})
        if self.command == "GET" and self.path in STATIC:
            name, mime = STATIC[self.path]
            return self.reply(200, (ROOT / "config/web" / name).read_bytes(), mime)
        token = self.headers.get("X-Dotfiles-Token", "")
        if not secrets.compare_digest(token.encode(), self.server.token.encode()):
            return self.reply(403, {"error": "起動時に表示された URL から開いてください。"})
        if self.command == "GET" and self.path == "/api/config":
            return self.reply(200, process("config"))
        if self.command != "POST" or self.path not in ("/api/save", "/api/preview"):
            return self.reply(404, {"error": "Not found"})
        if self.headers.get("Origin") != "http://" + host:
            return self.reply(403, {"error": "Invalid origin"})
        if self.headers.get_content_type() != "application/json":
            return self.reply(415, {"error": "Expected JSON"})
        size = int(self.headers.get("Content-Length", "0"))
        if not 0 < size <= 65536:
            return self.reply(413, {"error": "Invalid request size"})
        payload = json.loads(self.rfile.read(size).decode(), object_pairs_hook=unique_object)
        self.reply(200, process(self.path.split("/")[-1], payload))

    def do_GET(self):
        try:
            self.handle_request()
        except Conflict as exc:
            self.reply(409, {"error": str(exc)})
        except (ValueError, RecursionError) as exc:
            self.reply(400, {"error": str(exc)})
        except OSError as exc:
            self.reply(500, {"error": str(exc)})

    do_POST = do_GET


def serve(no_open):
    process("config")
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.token = secrets.token_urlsafe(32)
        url = f"http://127.0.0.1:{server.server_port}/#{server.token}"
        print(f"Open {url}\nPress Ctrl+C to stop.", flush=True)
        if not no_open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def main():
    parser = argparse.ArgumentParser(prog="./dotfiles")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("config").add_argument("--no-open", action="store_true")
    commands.add_parser("generate").add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.command == "config":
        serve(args.no_open)
        return 0
    result = process("check" if args.check else "generate")
    for warning in result["warnings"]:
        print(warning, file=sys.stderr)
    if result["diff"]:
        if args.check:
            print(result["diff"])
            return 1
        print("Generated dotfiles. Review with git diff.")
    else:
        print("Generated files are up to date.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, Conflict) as exc:
        sys.exit(str(exc))

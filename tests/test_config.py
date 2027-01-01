"""Run with python3 -B -m unittest discover -s tests. Never touch real dotfiles."""
import http.client
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
from threading import Thread
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "config"))
import cli
import model


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.settings = json.loads((ROOT / cli.SETTINGS).read_text())

    def test_tracked_files_are_current(self):
        self.assertEqual(model.validate(self.settings), [])
        for path, text in model.render(self.settings).items():
            self.assertEqual((ROOT / path).read_text(), text, path)

    def test_palette_reaches_all_terminals(self):
        for preset in json.loads((ROOT / "config/palettes.json").read_text()).values():
            self.settings["colors"] = preset
            for path, text in model.render(self.settings).items():
                if not path.endswith(".vim"):
                    self.assertIn(preset["accent"], text, path)

    def test_shared_keys_reach_all_consumers(self):
        self.settings["keys"].update({"pane.left": "a", "shell.history": "C-r"})
        files = model.render(self.settings)
        for app in ("wezterm", "nvim"):
            self.assertIn('["pane.left"] = "a"', files[f"stow/home/.config/{app}/lua/core/profile.lua"])
        self.assertIn("'a'", files["stow/home/.config/tmux/profile.conf"])
        self.assertIn("ctrl-r fzf-history-widget", files["stow/home/.config/fish/profile.fish"])
        self.assertIn("'^r' fzf-history-widget", files["stow/home/.config/zsh/profile.zsh"])

    def test_disable_plugins(self):
        for name in self.settings["plugins"]:
            self.settings["plugins"][name] = False
        files = model.render(self.settings)
        self.assertNotIn("source ", files["stow/home/.config/zsh/profile.zsh"])
        self.assertNotIn("autosuggest-accept", files["stow/home/.config/zsh/profile.zsh"])
        self.assertNotIn("easymotion", files["stow/home/.config/ideavim/profile.vim"])
        self.assertNotIn("= true", files["stow/home/.config/nvim/lua/core/profile.lua"])

    def test_every_direct_neovim_spec_is_controlled(self):
        plugins = ROOT / "stow/home/.config/nvim/lua/plugins"
        text = "\n".join(p.read_text() for p in plugins.glob("*.lua"))
        ids = {f"nvim.{name}" for name in re.findall(r'^        "[^/"]+/([^"]+)",', text, re.M)}
        toggles = set(re.findall(r'cond = plugins\["([^"]+)"\]', text))
        self.assertEqual(ids, toggles)
        self.assertEqual(ids, {name for name in self.settings["plugins"] if name.startswith("nvim.")})

    def test_dependency_and_key_conflicts(self):
        self.settings["plugins"]["nvim.nvim-navic"] = False
        with self.assertRaisesRegex(ValueError, "navbuddy"):
            model.validate(self.settings)
        self.settings["plugins"]["nvim.nvim-navbuddy"] = False
        keys = self.settings["keys"]
        keys["nvim.cmp_snippet"] = "<C-K>"
        self.assertIn("tmux.prefix", model.validate(self.settings)[0])
        for name, value in [("nvim.rename", "sh"), ("pane.left", "k"), ("shell.history", "C-g"),
                            ("nvim.cmp_next", "<C-p>"), ("tmux.new_window", "C-k"),
                            ("wezterm.leader", "C-k")]:
            with self.subTest(name=name), patch.dict(keys, {name: value}), self.assertRaises(ValueError):
                model.validate(self.settings)

    def test_reject_arbitrary_input(self):
        for group, name, value in [("colors", "accent", "#abc;"), ("keys", "shell.cd", "C-a\nexit"),
                                   ("keys", "tmux.reload", "$(id)"), ("keys", "nvim.hover", "<Cmd>q<CR>"),
                                   ("plugins", "nvim.nvim-cmp", 1), ("keys", "../../path", "h")]:
            with self.subTest(name=name), patch.dict(self.settings[group], {name: value}), self.assertRaises(ValueError):
                model.render(self.settings)


class ServerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        shutil.copytree(ROOT / "config", root / "config")
        override = patch.object(cli, "ROOT", root)
        override.start()
        self.addCleanup(override.stop)
        cli.process("generate")
        self.server = cli.ThreadingHTTPServer(("127.0.0.1", 0), cli.Handler)
        self.server.token = "test-only"
        self.addCleanup(self.server.server_close)
        thread = Thread(target=self.server.serve_forever, args=(0.02,), daemon=True)
        thread.start()
        self.addCleanup(self.server.shutdown)

    def request(self, path, *, data=None, status=200, extra=None):
        conn = http.client.HTTPConnection(*self.server.server_address, timeout=3)
        headers = {"X-Dotfiles-Token": "test-only", "Content-Type": "application/json",
                   "Origin": f"http://127.0.0.1:{self.server.server_port}"}
        headers.update(extra or {})
        try:
            conn.request("GET" if data is None else "POST", path,
                         body=None if data is None else json.dumps(data), headers=headers)
            response = conn.getresponse()
            body = response.read()
            self.assertEqual(status, response.status, body)
            return json.loads(body) if "application/json" in response.getheader("Content-Type") else body
        finally:
            conn.close()

    def test_access_and_static_routes(self):
        for path in ("/", "/app.js", "/style.css"):
            self.assertTrue(self.request(path))
        self.request("/../config/settings.json", status=404)
        self.request("/api/config", extra={"X-Dotfiles-Token": ""}, status=403)
        self.request("/api/config", extra={"Host": "example.com"}, status=403)
        self.request("/api/save", extra={"Origin": "https://example.com"}, data={}, status=403)
        self.request("/api/save", extra={"Content-Type": "text/plain"}, data={}, status=415)
        self.request("/api/save", data="x" * 65537, status=413)
        self.request("/api/save", data={}, status=400)

    def draft(self):
        data = self.request("/api/config")
        data["settings"]["colors"]["accent"] = "#123456"
        return {k: data[k] for k in ("revision", "settings")}

    def test_preview_save_and_stale_write(self):
        draft = self.draft()
        plan = self.request("/api/preview", data=draft)
        self.assertIn("#123456", plan["diff"])
        self.assertEqual(draft["revision"], self.request("/api/config")["revision"])
        saved = self.request("/api/save", data=draft)
        self.assertEqual(plan["diff"], saved["diff"])
        self.assertEqual(saved["revision"], self.request("/api/config")["revision"])
        self.assertEqual(cli.process("check")["diff"], "")
        self.request("/api/save", data=draft, status=409)

    def test_changed_output_and_symlink(self):
        draft = self.draft()
        file = cli.ROOT / "stow/home/.config/starship.toml"
        file.write_text("# manual change")
        self.request("/api/save", data=draft, status=409)
        self.assertEqual(file.read_text(), "# manual change")
        file.unlink()
        file.symlink_to(cli.ROOT / cli.SETTINGS)
        self.request("/api/save", data=draft, status=400)

    def test_rollback(self):
        draft = self.draft()
        replace = os.replace

        def fail_second(src, dst):
            if str(dst).endswith("profile.conf"):
                raise OSError("Simulated write failure")
            replace(src, dst)

        with patch.object(os, "replace", fail_second):
            self.request("/api/save", data=draft, status=500)
        self.assertEqual(draft["revision"], self.request("/api/config")["revision"])

"use strict";

const $ = selector => document.querySelector(selector);
const token = location.hash.slice(1);
const apps = {
  pane: "ペイン共通", wezterm: "WezTerm", tmux: "tmux", shell: "fish / Zsh",
  nvim: "Neovim", zsh: "Zsh", ideavim: "IdeaVim"
};
const hints = {
  pane: "WezTerm・tmux・Neovim のプレフィックスの後に押す英字 1 文字",
  wezterm: "リーダーは C-j 形式。続くキーは英字、Space、Left など",
  tmux: "プレフィックスは C-k 形式。コピーモード内のキーは単独で入力",
  shell: "fzf の操作。Ctrl と英字は C-p の形式で入力",
  nvim: "Vim 形式で入力（例 <C-l>、<Leader>s）。リーダーは空白を含む 1 文字",
  zsh: "Ctrl と英字は C-f の形式で入力",
  ideavim: "リーダーは Space、英字、カンマのいずれか。エラー移動は英字 1〜3 文字"
};
const labels = {
  bg: "背景", fg: "文字", muted: "補助色", accent: "アクセント", green: "緑",
  orange: "オレンジ", red: "赤", yellow: "黄", purple: "紫", cyan: "シアン",
  left: "左へ移動", down: "下へ移動", up: "上へ移動", right: "右へ移動",
  split_right: "右に分割", split_down: "下に分割", leader: "リーダー", prefix: "プレフィックス",
  fullscreen: "全画面を切り替え", copy: "コピーモードに入る", quick_select: "クイック選択",
  new_tab: "新規タブ", previous_tab: "前のタブ", next_tab: "次のタブ",
  resize_left: "境界を左へ", resize_right: "境界を右へ", resize_down: "境界を下へ", resize_up: "境界を上へ",
  zoom: "ペインを拡大", opacity: "透過を切り替え", font_size: "文字サイズを切り替え",
  new_window: "新規ウィンドウ", close_window: "ウィンドウを閉じる",
  previous_window: "前のウィンドウ", next_window: "次のウィンドウ",
  swap_previous: "前のペインと交換", swap_next: "次のペインと交換", enter_copy: "コピーモードに入る",
  copy_select: "コピー・選択開始", copy_yank: "コピー・選択範囲をコピー",
  copy_down: "コピー・半ページ下へ", copy_up: "コピー・半ページ上へ", reload: "設定を再読込",
  history: "履歴検索", cd: "ディレクトリ移動", log_toggle: "Git ログの並べ替え", log_show: "コミットの詳細",
  accept: "入力候補を確定", hop: "リーダーに続く単語ジャンプ", next_error: "次のエラー", previous_error: "前のエラー",
  pane_prefix: "ペイン操作のプレフィックス", move_up: "行を上へ", move_down: "行を下へ",
  tab_new: "新規タブ", tab_close: "タブを閉じる", tab_detach: "新しいタブへ移動",
  terminal_escape: "ターミナルモードを終了", toggle_number: "行番号を切り替え",
  mouse_left: "無効化・左クリック", mouse_right: "無効化・右クリック", mouse_double: "無効化・ダブルクリック",
  mouse_triple: "無効化・3 回クリック", mouse_quadruple: "無効化・4 回クリック",
  hover: "ホバー表示", rename: "名前変更", diagnostic: "診断を表示",
  diagnostic_next: "次の診断", diagnostic_prev: "前の診断", definition: "定義へ移動", references: "参照を検索",
  comment: "コメントを切り替え", comment_line: "行のコメントを切り替え", hunk_next: "次の変更箇所", hunk_prev: "前の変更箇所",
  cmp_previous: "補完・前の候補", cmp_next: "補完・次の候補", cmp_complete: "補完・候補を表示",
  cmp_close: "補完・閉じる", cmp_snippet: "補完・スニペット展開／移動", cmp_confirm: "補完・確定",
  code_actions: "コードアクション", find_files: "ファイル検索", git_files: "Git 管理ファイルの検索",
  live_grep: "全文検索", diagnostics: "診断一覧", old_files: "最近のファイル", file_browser: "ファイルブラウザ",
  command_history: "コマンド履歴", telescope_close: "Telescope を閉じる", telescope_delete_word: "Telescope で単語を削除",
  telescope_parent: "Telescope で親ディレクトリへ", telescope_insert: "Telescope で挿入モードへ",
  hop_word: "単語へジャンプ", navbuddy: "シンボルツリーを開く"
};
const plugins = {
  "nvim-autopairs": "括弧の自動補完", "nvim-ts-autotag": "HTML タグの自動補完", "nvim-surround": "囲み文字の編集",
  "Comment.nvim": "コメント切り替え", "formatter.nvim": "外部フォーマッター連携", "nvim-lint": "外部リンター連携",
  "gitsigns.nvim": "Git 差分表示", "nvim-treesitter": "構文解析・ハイライト", "nvim-bqf": "Quickfix の拡張",
  "rust.vim": "Rust の編集支援", "satysfi.vim": "SATySFi の編集支援", "copilot.vim": "GitHub Copilot による補完",
  "nvim-cmp": "入力補完・スニペット", "nvim-lspconfig": "言語サーバー連携", "actions-preview.nvim": "コードアクションのプレビュー",
  "telescope.nvim": "ファイル・テキスト検索", "hop.nvim": "単語へのジャンプ", "nvim-navic": "現在のシンボルを表示",
  "nvim-navbuddy": "シンボルツリー（nvim-navic が必要）", "nightfox.nvim": "エディタの配色",
  "lualine.nvim": "ステータスライン", "noice.nvim": "メッセージ・コマンド表示", "hlchunk.nvim": "コードブロックの強調",
  "zsh-autosuggestions": "入力候補の表示", "zsh-syntax-highlighting": "構文ハイライト",
  surround: "囲み文字の編集", easymotion: "単語へのジャンプ"
};

let saved, draft, revision, presets, tab = "colors";
let checkId = 0, timer, saving = false, reviewId = 0;

function element(tag, text = "", className = "") {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = className;
  return node;
}

function message(selector, text, success = false) {
  const node = $(selector);
  node.hidden = !text;
  node.textContent = text;
  node.classList.toggle("success", success);
}

async function api(action) {
  const headers = { "X-Dotfiles-Token": token };
  const options = { headers, cache: "no-store" };
  if (action !== "config") {
    headers["Content-Type"] = "application/json";
    options.method = "POST";
    options.body = JSON.stringify({ revision, settings: draft });
  }
  const response = await fetch("/api/" + action, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "設定を読み込めませんでした。");
  return data;
}

function changed() {
  ++reviewId;
  let count = 0;
  for (const group of Object.keys(draft)) {
    count += Object.keys(draft[group]).filter(key => draft[group][key] !== saved[group][key]).length;
  }
  $("#review").disabled = $("#reset").disabled = !count;
  $("#count").textContent = count ? "(" + count + ")" : "";
  $("#status").textContent = count ? count + " 件の未保存の変更" : "保存済み";
  message("#message", "");
}

// Keep the last valid color visible while a partial hex value is being typed.
const validColor = value => /^#[a-f\d]{6}$/i.test(value);

function contrast(a, b) {
  function luminance(value) {
    const [r, g, b] = value.slice(1).match(/../g).map(pair => {
      const x = parseInt(pair, 16) / 255;
      return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4;
    });
    return .2126 * r + .7152 * g + .0722 * b;
  }
  const x = luminance(a), y = luminance(b);
  return (Math.max(x, y) + .05) / (Math.min(x, y) + .05);
}

function previewColors(compare = false) {
  const colors = compare ? saved.colors : draft.colors;
  $("#compare").setAttribute("aria-pressed", String(compare));
  $("#compare").textContent = compare ? "編集中の配色に戻る" : "保存済みの配色を見る";
  $("#preset").value = Object.keys(presets).find(name =>
    Object.keys(draft.colors).every(k => presets[name][k] === draft.colors[k])) || "";
  for (const [key, value] of Object.entries(colors)) {
    if (validColor(value)) $(".terminal").style.setProperty("--" + key, value);
  }
  const valid = Object.values(colors).every(validColor);
  const ratio = valid && contrast(colors.bg, colors.fg);
  $("#contrast").classList.toggle("low", !valid || ratio < 4.5);
  $("#contrast").textContent = valid ? "背景と文字のコントラスト比  " + ratio.toFixed(2) + " : 1" +
    (ratio < 4.5 ? "　文字が読みにくい可能性があります。" : "") : "色は # と 6 桁の 16 進数で入力してください。";
}

function swatches() {
  $("#swatches").replaceChildren();
  for (const [key, value] of Object.entries(draft.colors)) {
    const item = element("div", "", "swatch");
    const picker = element("input"), hex = element("input", "", "hex");
    const label = element("label", labels[key]);
    picker.type = "color";
    picker.setAttribute("aria-label", labels[key] + "の色を選択");
    label.htmlFor = hex.id = "color-" + key;
    hex.spellcheck = false;
    hex.maxLength = 7;
    function update(color, edited = true) {
      draft.colors[key] = color;
      if (validColor(color)) picker.value = color;
      hex.value = color;
      hex.setAttribute("aria-invalid", String(!validColor(color)));
      item.classList.toggle("changed", color !== saved.colors[key]);
      if (edited) {
        previewColors();
        changed();
      }
    }
    picker.oninput = () => update(picker.value);
    hex.oninput = () => update(hex.value);
    item.append(picker, label, hex);
    $("#swatches").append(item);
    update(value, false);
  }
  previewColors();
  changed();
}

function checkSettings() {
  const id = ++checkId;
  clearTimeout(timer);
  message("#warnings", "");
  timer = setTimeout(async () => {
    try {
      const result = await api("preview");
      if (id === checkId) message("#warnings", result.warnings.join("\n"));
    } catch (error) {
      if (id === checkId) message("#warnings", error.message);
    }
  }, 350);
}

function makeRow(key, title, description) {
  const row = element("label", "", "row");
  const label = element("span", title);
  label.append(element("small", description));
  const input = element("input");
  const plugin = tab === "plugins";
  if (plugin) {
    input.type = "checkbox";
    input.setAttribute("role", "switch");
    input.checked = draft.plugins[key];
  } else {
    input.type = "text";
    input.value = draft.keys[key] === " " ? "Space" : draft.keys[key];
    input.autocapitalize = "off";
    input.spellcheck = false;
    input.autocomplete = "off";
  }
  input.name = key;
  row.classList.toggle("changed", draft[tab][key] !== saved[tab][key]);
  input.oninput = () => {
    const space = key === "nvim.leader" && input.value === "Space";
    draft[tab][key] = plugin ? input.checked : space ? " " : input.value;
    row.classList.toggle("changed", draft[tab][key] !== saved[tab][key]);
    changed();
    checkSettings();
  };
  row.append(label, input);
  return row;
}

function list() {
  const group = $("#groups");
  const query = $("#search").value.toLowerCase().trim();
  group.replaceChildren();
  for (const [app, name] of Object.entries(apps)) {
    if ($("#filter").value && $("#filter").value !== app) continue;
    const section = element("div", "", "group");
    const heading = element("h3", name);
    if (tab === "keys") heading.append(element("small", hints[app]));
    section.append(heading);
    for (const [key, value] of Object.entries(draft[tab])) {
      if (!key.startsWith(app + ".")) continue;
      const id = key.slice(app.length + 1);
      const title = tab === "keys" ? labels[id] || id : id;
      const description = tab === "keys" ? key : plugins[id] || "";
      if (![name, key, title, description, value].join(" ").toLowerCase().includes(query)) continue;
      section.append(makeRow(key, title, description));
    }
    if (section.children.length > 1) group.append(section);
  }
  if (!group.children.length) group.append(element("p", "一致する設定はありません。"));
}

function showTab(next) {
  tab = next;
  document.querySelectorAll("[data-tab]").forEach(button => {
    button.setAttribute("aria-pressed", String(button.dataset.tab === tab));
  });
  $("#colors").hidden = tab !== "colors";
  $("#list").hidden = tab === "colors";
  window.scrollTo(0, 0);
  if (tab === "colors") return;
  const keys = tab === "keys";
  $("#heading").textContent = keys ? "キー割り当て" : "プラグイン";
  $("#hint").textContent = keys ? "アプリ名、操作名、割り当てたキーで検索できます。" : "起動時に有効にする拡張を選択します。";
  $("#search").placeholder = keys ? "キーや操作を検索" : "プラグインを検索";
  $("#search").value = "";
  $("#filter").replaceChildren(new Option("すべて", ""));
  for (const [app, name] of Object.entries(apps)) {
    if (Object.keys(draft[tab]).some(key => key.startsWith(app + "."))) {
      $("#filter").add(new Option(name, app));
    }
  }
  list();
}

function renderDiff(diff) {
  $("#diff").replaceChildren();
  for (const line of diff.split("\n")) {
    const type = { "+": "add", "-": "remove", "@": "range" }[line[0]];
    $("#diff").append(element("span", line || " ", type));
  }
  $("#diff").scrollTo(0, 0);
}

async function review() {
  const id = ++reviewId;
  $("#review").disabled = true;
  $("#save").disabled = true;
  $("#diff").textContent = "差分を取得中…";
  message("#notice", "");
  $("#dialog").showModal();
  try {
    const data = await api("preview");
    if (id !== reviewId) return;
    renderDiff(data.diff || "変更はありません。");
    message("#notice", data.warnings.join("\n"));
    $("#save").disabled = !data.diff;
  } catch (error) {
    if (id !== reviewId) return;
    $("#diff").textContent = "";
    message("#notice", error.message);
  } finally {
    if (id === reviewId) $("#review").disabled = false;
  }
}

async function save() {
  saving = true;
  $("#save").disabled = $("#close").disabled = $("#cancel").disabled = true;
  try {
    const result = await api("save");
    ++checkId;
    clearTimeout(timer);
    revision = result.revision;
    saved = structuredClone(draft);
    $("#dialog").close();
    swatches();
    if (tab !== "colors") list();
    message("#warnings", result.warnings.join("\n"));
    window.scrollTo(0, 0);
    message("#message", "保存しました。初回は ./dotfiles install でリンクしてください。変更はアプリの再起動後、tmux は新しいサーバーで反映されます。", true);
  } catch (error) {
    message("#notice", error.message);
  } finally {
    saving = false;
    $("#close").disabled = $("#cancel").disabled = false;
  }
}

async function init() {
  const data = await api("config");
  ({ settings: saved, revision, presets } = data);
  draft = structuredClone(saved);
  $("#preset").add(new Option("カスタム", ""));
  $("#preset").options[0].disabled = true;
  for (const name of Object.keys(presets)) $("#preset").add(new Option("プリセット  ·  " + name, name));
  $("#preset").onchange = () => {
    draft.colors = { ...presets[$("#preset").value] };
    swatches();
  };
  $("#compare").onclick = () => previewColors($("#compare").getAttribute("aria-pressed") !== "true");
  $("#search").oninput = $("#filter").onchange = list;
  document.querySelectorAll("[data-tab]").forEach(button => {
    button.onclick = () => showTab(button.dataset.tab);
  });
  $("#reset").onclick = () => {
    if (!confirm("すべての未保存の変更を破棄しますか？")) return;
    draft = structuredClone(saved);
    swatches();
    if (tab !== "colors") list();
    checkSettings();
  };
  $("#review").onclick = review;
  $("#save").onclick = save;
  $("#close").onclick = $("#cancel").onclick = () => $("#dialog").close();
  $("#dialog").onclose = () => { if (!saving) $("#review").disabled = $("#reset").disabled; };
  $("#dialog").oncancel = event => { if (saving) event.preventDefault(); };
  swatches();
  showTab("colors");
  message("#warnings", data.warnings.join("\n"));
}

init().catch(error => {
  $("#status").textContent = "接続できません";
  message("#message", "./dotfiles config の起動時に表示された URL で開き直してください。\n" + error.message);
});

# Makrdown-PDF
#
# Copyright (c) 2026 led-mirage
# このソースコードは MITライセンス の下でライセンスされています。
# ライセンスの詳細については、このプロジェクトのLICENSEファイルを参照してください。

import argparse
import base64
import os
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from html import escape
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt
from markdown_it.token import Token
from playwright.sync_api import Error as BrowserError, sync_playwright


ASSETS = Path(__file__).resolve().parent / "assets"
MD = MarkdownIt("commonmark", {"html": False}).enable(["table", "strikethrough"])
EXTENSIONS = {".md", ".markdown"}
IMAGE_TYPES = {".jpg": "jpeg", ".jpeg": "jpeg", ".png": "png", ".gif": "gif",
               ".webp": "webp", ".bmp": "bmp", ".svg": "svg+xml"}


def natural_key(path: Path):
    return [int(s) if s.isdecimal() else s for s in re.split(r"(\d+)", path.as_posix().casefold())]


def slug(text: str) -> str:
    return re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", text.strip().lower()))


def inline_text(token: Token) -> str:
    return "".join(t.content for t in token.children or []
                   if t.type in ("text", "code_inline", "image")).strip()


@dataclass
class Chapter:
    path: Path
    anchor: str
    tokens: list[Token]
    title: str
    headings: dict[str, str] = field(default_factory=dict)
    links: list[Path] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def read_chapter(path: Path, index: int) -> Chapter:
    try:
        source = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError(f"UTF-8で保存してください。\n{path}") from exc
    tokens = MD.parse(source)
    chapter = Chapter(path, f"doc{index}", tokens, path.stem)
    used = set()
    for i, token in enumerate(tokens):
        if token.type != "heading_open":
            continue
        text = inline_text(tokens[i + 1])
        if not used and text:
            chapter.title = text
        base = slug(text)
        key = base
        suffix = 0
        while key in used:
            suffix += 1
            key = f"{base}-{suffix}"
        used.add(key)
        anchor = f"{chapter.anchor}-h{len(used)}"
        token.attrSet("id", anchor)
        chapter.headings.setdefault(key, anchor)
        chapter.headings.setdefault(text, anchor)
    return chapter


def local_path(root: Path, source: Path, name: str) -> Path | None:
    # 絶対ドライブ、共有フォルダ、入力フォルダの外は読み込まない。
    name = name.replace("\\", "/")
    if ":" in name or name.startswith("//") or "\0" in name:
        return None
    base = root if name.startswith("/") else source.parent
    path = (base / name.lstrip("/")).resolve()
    return path if path.is_relative_to(root) else None


def rewrite_links(root: Path, chapter: Chapter, lookup: Callable[[Path], Chapter | None]):
    for block in chapter.tokens:
        for token in block.children or []:
            if token.type != "link_open":
                continue
            href = token.attrGet("href") or ""
            url = urlsplit(href)
            if url.scheme in ("https", "http", "mailto"):
                continue
            name, fragment = unquote(url.path), unquote(url.fragment)
            dest = None
            if not url.scheme and not url.netloc:
                path = local_path(root, chapter.path, name) if name else chapter.path
                if path:
                    dest = lookup(path)
                    if not dest and path.name and not path.suffix:
                        dest = lookup(path.with_suffix(".md"))
            if dest:
                chapter.links.append(dest.path)
                target = dest.anchor
                if fragment:
                    target = dest.headings.get(fragment) or dest.headings.get(slug(fragment))
                    if not target:
                        chapter.warnings.append(f"見出しがないため章の先頭へ移動  {unquote(href)}")
                        target = dest.anchor
                token.attrSet("href", "#" + target)
            else:
                chapter.warnings.append(f"リンク先なし、または対象外  {unquote(href)}")
                token.attrs.pop("href", None)
                token.attrSet("class", "missing")


def embed_images(root: Path, chapter: Chapter):
    for block in chapter.tokens:
        for token in block.children or []:
            if token.type != "image":
                continue
            url = urlsplit(token.attrGet("src") or "")
            name = unquote(url.path)
            path = None if url.scheme or url.netloc else local_path(root, chapter.path, name)
            mime = IMAGE_TYPES.get(path.suffix.lower()) if path else None
            if mime and path.is_file():
                data = base64.b64encode(path.read_bytes()).decode("ascii")
                token.attrSet("data-image-path", name)
                token.attrSet("src", f"data:image/{mime};base64,{data}")
            else:
                chapter.warnings.append(f"画像なし、または対象外  {name}")
                token.type = "text"
                token.content = f"［画像：{token.content or name}］"


def collect(root: Path, flat=False, start: Path | None = None) -> list[Chapter]:
    if not root.is_dir():
        raise ValueError(f"フォルダが見つかりません。\n{root}")

    def stop_on_read_error(exc: OSError):
        # os.walk の既定動作では、読めないフォルダが通知なく収録から抜ける。
        folder = exc.filename or root
        reason = exc.strerror or str(exc)
        raise OSError(f"フォルダを読み取れないため、変換を中止しました。\n{folder}\n{reason}") from exc

    paths = []
    for folder, dirs, files in os.walk(root, onerror=stop_on_read_error):
        dirs[:] = [] if flat else [d for d in dirs if not d.startswith(".")
                                   and d != "node_modules" and not (Path(folder) / d).is_symlink()
                                   and not os.path.isjunction(Path(folder) / d)]
        for name in files:
            path = Path(folder) / name
            if path.suffix.lower() in EXTENSIONS and not name.startswith(".") and not path.is_symlink():
                paths.append(path)
    if not paths:
        raise ValueError("対象のMarkdownファイルがありません。")
    indices = {p: i for i, p in enumerate(sorted(paths, key=natural_key))}
    chapters = {}

    def lookup(path: Path) -> Chapter | None:
        if path not in indices:
            return None
        if path not in chapters:
            chapters[path] = read_chapter(path, indices[path])
        return chapters[path]

    if start is not None:
        first = (root / start).resolve()
        if first not in indices:
            raise ValueError(f"開始ファイルが対象に含まれていません。\n{first}")
        stack = [first]
    else:
        stack = list(reversed(indices))
    ordered = {}
    while stack:
        path = stack.pop()
        if path not in ordered:
            chapter = lookup(path)
            rewrite_links(root, chapter, lookup)
            ordered[path] = chapter
            if start is not None:
                stack.extend(reversed(chapter.links))
    return list(ordered.values())


def read_print_css() -> str:
    if getattr(sys, "frozen", False):
        custom = Path(sys.executable).with_name("print.css")
        try:
            return custom.read_text(encoding="utf-8-sig")
        except FileNotFoundError:
            pass  # 外部CSSを置いていない場合だけ内蔵版を使う。
        except UnicodeDecodeError as exc:
            raise ValueError(f"CSSをUTF-8で保存してください。\n{custom}") from exc
        except OSError as exc:
            raise OSError(f"CSSを読み込めません。\n{custom}\n{exc}") from exc
    return (ASSETS / "print.css").read_text(encoding="utf-8-sig")


def build_html(root: Path, chapters: list[Chapter]) -> str:
    # CSSのコメントや文字列に含まれる終了タグでstyle要素を閉じないようにする。
    css = re.sub(r"</(?=style)", lambda _: r"<\/", read_print_css(), flags=re.IGNORECASE)
    title = escape(root.name or "Markdown")
    parts = [f'<!doctype html><html lang="ja"><meta charset="utf-8"><title>{title}</title>',
             f'<style>{css}</style><body><nav id="toc"><div class="label">CONTENTS</div>',
             f'<h1>{title}</h1><ol>']
    for i, c in enumerate(chapters, 1):
        filename = escape(c.path.relative_to(root).as_posix())
        parts.append(f'<li><a href="#{c.anchor}"><b>{i:02}</b>'
                     f'<span>{escape(c.title)}</span><small>{filename}</small></a></li>')
    parts.append("</ol></nav>")
    for i, c in enumerate(chapters, 1):
        embed_images(root, c)
        filename = escape(c.path.relative_to(root).as_posix())
        parts.append(f'<article id="{c.anchor}"><header><b>{i:02}</b> {filename}'
                     '<a href="#toc">目次へ戻る</a></header>')
        if not c.tokens or c.tokens[0].type != "heading_open":
            parts.append(f"<h1>{escape(c.path.stem)}</h1>")
        parts.append(MD.renderer.render(c.tokens, MD.options, {}))
        parts.append("</article>")
    return "".join(parts) + "</body></html>"


def print_pdf(html: str) -> tuple[bytes, list[list[str]]]:
    with sync_playwright() as pw:
        for channel in ("msedge", "chrome", None):
            try:
                browser = pw.chromium.launch(channel=channel, headless=True)
                break
            except BrowserError as exc:
                if channel is None:
                    raise RuntimeError("Edge または Chrome を起動できません。") from exc
        try:
            page = browser.new_page(java_script_enabled=False)
            # 仮のURLをメモリ上で処理し、PDF内リンクに必要な文書URLを与える。
            address = "https://markdown.localhost/"
            def respond(route):
                if route.request.url == address:
                    route.fulfill(content_type="text/html; charset=utf-8", body=html)
                else:
                    route.abort()
            page.route("**/*", respond)
            page.goto(address)
            # 読み込み完了後に一括で調べ、表示できない画像だけをテキストに置き換える。
            broken = page.evaluate("""async () => {
                const broken = [];
                for (const img of document.querySelectorAll("img[data-image-path]")) {
                    if (img.naturalWidth > 0) continue;
                    const path = img.dataset.imagePath;
                    broken.push([img.closest("article").id, path]);
                    img.replaceWith("［画像：" + (img.alt || path) + "］");
                }
                await document.fonts.ready;
                return broken;
            }""")
            pdf = page.pdf(
                format="A4", print_background=True, outline=True, tagged=True,
                margin={"top": "18mm", "right": "18mm", "bottom": "20mm", "left": "18mm"},
                display_header_footer=True, header_template="<span></span>",
                footer_template='<div style="width:100%;text-align:center;font-size:9px;'
                                'color:#536478"><span class="pageNumber"></span> / '
                                '<span class="totalPages"></span></div>',
            )
            return pdf, broken
        finally:
            browser.close()


def convert(folder: Path, output: Path, flat=False, start=None):
    root = folder.resolve()
    if output.suffix.lower() != ".pdf":
        raise ValueError("出力先には .pdf ファイルを指定してください。")
    chapters = collect(root, flat, start)
    pdf, broken = print_pdf(build_html(root, chapters))
    if broken:
        by_anchor = {c.anchor: c for c in chapters}
        for anchor, name in broken:
            by_anchor[anchor].warnings.append(f"画像を読み込めませんでした  {name}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=output.parent, delete=False, suffix=".tmp") as tmp:
        temp_path = Path(tmp.name)
    try:
        temp_path.write_bytes(pdf)
        temp_path.replace(output)
    finally:
        temp_path.unlink(missing_ok=True)
    warnings = [f"{c.path.relative_to(root)}  {msg}" for c in chapters for msg in c.warnings]
    return len(chapters), warnings


def enable_windows_dpi():
    """最初のウィンドウを作る前に、アプリ側で DPI に合わせて描画する設定にする。"""
    if sys.platform != "win32":
        return
    import ctypes

    user32 = ctypes.windll.user32
    # DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2
    context = ctypes.c_void_p(-4)
    if hasattr(user32, "SetProcessDpiAwarenessContext"):
        if user32.SetProcessDpiAwarenessContext(context):
            return
        # 起動元がプロセスの設定を済ませている場合は GUI スレッドに適用。
        if user32.SetThreadDpiAwarenessContext(context):
            return
    try:
        if ctypes.windll.shcore.SetProcessDpiAwareness(2) == 0:
            return
    except (AttributeError, OSError):
        pass
    user32.SetProcessDPIAware()


def track_window_dpi(window):
    """モニターの倍率が変わったときに、Tk のフォントを再計算する。"""
    if sys.platform != "win32":
        return
    import ctypes
    from tkinter import font

    user32 = ctypes.windll.user32
    if not hasattr(user32, "GetDpiForWindow"):
        return
    current_dpi = 0

    def update(event=None):
        nonlocal current_dpi
        if event is not None and event.widget is not window:
            return
        dpi = user32.GetDpiForWindow(ctypes.c_void_p(window.winfo_id()))
        if not dpi or dpi == current_dpi:
            return
        current_dpi = dpi
        window.tk.call("tk", "scaling", dpi / 72)
        # Tk 8.6 では scaling の変更だけでは作成済みのフォントが更新されない。
        for name in ("TkDefaultFont", "TkTextFont"):
            face = font.nametofont(name, root=window)
            face.configure(size=face.cget("size"))

    update()
    window.bind("<Configure>", update, add="+")


def gui():
    enable_windows_dpi()
    import tkinter as tk
    from concurrent.futures import ThreadPoolExecutor
    from tkinter import filedialog, messagebox, ttk
    from tkinter.scrolledtext import ScrolledText

    window = tk.Tk()
    track_window_dpi(window)
    icon = ASSETS / "Markdown-PDF.ico"
    if sys.platform == "win32" and icon.is_file():
        window.iconbitmap(default=str(icon))
    window.title("Markdown-PDF")
    frame = ttk.Frame(window, padding=18)
    frame.pack(fill="both", expand=True)
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(5, weight=1)
    folder = tk.StringVar()
    start_file = tk.StringVar()
    mode = tk.StringVar(value="links")
    status = tk.StringVar()
    executor = ThreadPoolExecutor(max_workers=1)

    def set_converting(active):
        state = ["disabled" if active else "!disabled"]
        for control in (*options.winfo_children(), entry, browse_button, save_button):
            control.state(state)

    def update_input():
        links = mode.get() == "links"
        source = start_file if links else folder
        input_label.configure(text="開始ファイル（Markdown）" if links else "Markdown のあるフォルダ")
        entry.configure(textvariable=source)
        if source.get():
            status.set("「PDF に保存」で保存先を選べます。")
        elif links:
            status.set("「参照…」で最初に読む Markdown ファイルを選んでください。")
        else:
            status.set("「参照…」でフォルダを選んでください。")

    def browse():
        if mode.get() == "links":
            source = start_file
            selected = filedialog.askopenfilename(
                title="開始ファイルを選択", filetypes=[("Markdown", "*.md *.markdown")])
        else:
            source = folder
            selected = filedialog.askdirectory(title="Markdown のあるフォルダを選択")
        if selected:
            source.set(selected)
            update_input()

    def finish(task, output):
        if not task.done():
            window.after(100, finish, task, output)
            return
        set_converting(False)
        try:
            count, warnings = task.result()
        except Exception as exc:
            status.set("PDF を保存できませんでした。")
            messagebox.showerror("変換エラー", str(exc))
            return
        status.set(f"{count} ファイルをまとめました。　警告 {len(warnings)} 件")
        log.insert("end", f"保存先　{output}\n\n" + "\n".join(warnings))

    def save():
        start = None
        if mode.get() == "links":
            start = Path(start_file.get().strip().strip('"')).resolve()
            if start.suffix.lower() not in EXTENSIONS or not start.is_file():
                messagebox.showerror("開始ファイルの確認", "開始ファイル（.md または .markdown）を選択してください。")
                return
            root = start.parent
        else:
            path = folder.get().strip().strip('"')
            root = Path(path)
            if not path or not root.is_dir():
                messagebox.showerror("フォルダの確認", "入力フォルダを選択してください。")
                return
        output = filedialog.asksaveasfilename(title="PDF の保存先", initialdir=root,
                                              initialfile=f"{root.name}.pdf", defaultextension=".pdf",
                                              filetypes=[("PDF", "*.pdf")])
        if not output:
            return
        task = executor.submit(convert, root, Path(output), mode.get() == "flat", start)
        set_converting(True)
        log.delete("1.0", "end")
        status.set("変換しています…")
        window.after(100, finish, task, output)

    options = ttk.LabelFrame(frame, text="収録するファイル", padding=10)
    options.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
    for key, label in [("all", "サブフォルダも含めてすべて（パス順）"),
                       ("flat", "フォルダ直下のみ（ファイル名順）"),
                       ("links", "開始ファイルからリンクをたどる（リンクの登場順）")]:
        ttk.Radiobutton(options, text=label, variable=mode, value=key,
                        command=update_input).pack(anchor="w", pady=2)
    input_label = ttk.Label(frame)
    input_label.grid(row=1, column=0, sticky="w")
    entry = ttk.Entry(frame, width=57)
    entry.grid(row=2, column=0, sticky="ew", pady=8)
    browse_button = ttk.Button(frame, text="参照…", command=browse)
    browse_button.grid(row=2, column=1, padx=(10, 0))
    save_button = ttk.Button(frame, text="PDF に保存…", command=save)
    save_button.grid(row=3, column=0, columnspan=2, sticky="e", pady=6)
    ttk.Label(frame, textvariable=status).grid(row=4, column=0, columnspan=2, sticky="w", pady=6)
    log = ScrolledText(frame, height=7, width=62, wrap="char", font="TkTextFont")
    log.grid(row=5, column=0, columnspan=2, sticky="nsew")
    update_input()
    window.mainloop()
    executor.shutdown()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", type=Path, help="入力フォルダ（省略すると画面を開く）")
    parser.add_argument("-o", "--output", type=Path, help="保存先のPDF")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--flat", action="store_true", help="サブフォルダを除外")
    group.add_argument("--start", type=Path, help="入力フォルダ内の開始ファイルからリンクをたどる")
    args = parser.parse_args()
    if not args.folder:
        if args.output or args.flat or args.start:
            parser.error("入力フォルダを指定してください。")
        gui()
        return
    root = args.folder.resolve()
    output = args.output or root / f"{root.name}.pdf"
    try:
        count, warnings = convert(root, output, args.flat, args.start)
    except (OSError, ValueError, RuntimeError, BrowserError) as exc:
        sys.exit(f"変換エラー　{exc}")
    for warning in warnings:
        print(f"警告　{warning}", file=sys.stderr)
    print(f"{count} ファイルを保存しました。　{output.resolve()}")


if __name__ == "__main__":
    main()

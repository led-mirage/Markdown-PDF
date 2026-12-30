import base64
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pypdf import PdfReader

from src.md_to_pdf import (
    build_html, collect, convert, enable_windows_dpi, gui, last_mode_file,
    load_last_mode, save_last_mode, track_window_dpi,
)


@unittest.skipUnless(sys.platform == "win32", "Windows のビルド")
class BuildTests(unittest.TestCase):
    def test_build_python_patch_version(self):
        import platform
        import shutil

        checker = Path(__file__).resolve().parents[1] / "scripts/check_build_python.py"
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            script = shutil.copyfile(checker, root / "scripts" / checker.name)
            actual = platform.python_version()
            major, minor, patch = sys.version_info[:3]
            other = f"{major}.{minor}.{patch + 1}"
            for recommended, args, warn in [
                (actual, [], False), (other, ["--bootstrap"], False), (other, [], True),
            ]:
                with self.subTest(recommended=recommended, args=args):
                    (root / ".python-version").write_text(recommended, encoding="utf-8")
                    result = subprocess.run([sys.executable, "-I", str(script), *args],
                                            capture_output=True, timeout=30)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(b"Warning:" in result.stderr, warn)
                    if warn:
                        self.assertIn(actual.encode(), result.stderr)
                        self.assertIn(recommended.encode(), result.stderr)

    def test_build_rejects_different_minor_version(self):
        import shutil

        scripts = Path(__file__).resolve().parents[1] / "scripts"
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            for name in ("build.bat", "check_build_python.py"):
                shutil.copyfile(scripts / name, root / "scripts" / name)
            major, minor, patch = sys.version_info[:3]
            required = f"{major}.{minor + 1}.0"
            (root / ".python-version").write_text(required, encoding="utf-8")
            subprocess.run([sys.executable, "-m", "venv", "--without-pip", ".venv"],
                           cwd=root, check=True, timeout=30)
            result = subprocess.run([str(root / "scripts/build.bat")], cwd=root,
                                    capture_output=True, timeout=30)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(f"Expected Python {major}.{minor + 1}.x, found {major}.{minor}.{patch}".encode(),
                          result.stderr)
            self.assertNotIn(b"Installing build dependencies", result.stdout)


@unittest.skipUnless(sys.platform == "win32", "Windows の操作画面")
class GuiInputTests(unittest.TestCase):
    def test_restore_last_mode(self):
        from unittest.mock import patch
        import tkinter as tk

        enable_windows_dpi()
        with TemporaryDirectory() as tmp, patch.dict(os.environ, LOCALAPPDATA=tmp):
            self.assertEqual(load_last_mode(), "links")
            for mode in ("all", "flat", "links", "single"):
                with self.subTest(mode=mode):
                    save_last_mode(mode)
                    window = tk.Tk()
                    window.withdraw()
                    try:
                        with patch.object(tk, "Tk", return_value=window), patch.object(window, "mainloop"):
                            gui()
                        frame = window.winfo_children()[0]
                        buttons = frame.grid_slaves(row=0)[0].winfo_children()
                        selected = [w.cget("value") for w in buttons if w.instate(["selected"])]
                        self.assertEqual(selected, [mode])
                        self.assertEqual(frame.grid_slaves(row=2, column=0)[0].get(), "")
                    finally:
                        window.destroy()
            for invalid in (b"", b"unknown", b"\xff"):
                last_mode_file().write_bytes(invalid)
                self.assertEqual(load_last_mode(), "links")

    def test_browse_and_save(self):
        from concurrent.futures import Future
        from unittest.mock import patch
        import tkinter as tk
        from tkinter import filedialog, messagebox

        enable_windows_dpi()
        window = tk.Tk()
        window.withdraw()
        self.addCleanup(window.destroy)
        with (
            TemporaryDirectory() as tmp,
            patch.dict(os.environ, LOCALAPPDATA=tmp),
            patch.object(tk, "Tk", return_value=window),
            patch.object(window, "mainloop"),
            patch.object(window, "after") as after,
            patch("concurrent.futures.ThreadPoolExecutor") as pool,
            patch.object(filedialog, "askopenfilename") as pick_file,
            patch.object(filedialog, "askdirectory") as pick_folder,
            patch.object(filedialog, "asksaveasfilename") as pick_pdf,
            patch.object(messagebox, "showerror") as error,
            patch.object(os, "startfile") as startfile,
        ):
            root = Path(tmp).resolve()
            start = root / "目次.md"
            start.write_text("# 目次", encoding="utf-8")
            pick_file.return_value = str(start)
            pick_folder.return_value = str(root)
            pick_pdf.return_value = ""
            gui()
            version_file = Path(__file__).resolve().parents[1] / "src/assets/version.txt"
            version = version_file.read_text(encoding="utf-8").strip()
            self.assertRegex(version, r"^[0-9]+\.[0-9]+\.[0-9]+$")
            self.assertEqual(window.title(), f"Markdown-PDF v{version}")
            frame = window.winfo_children()[0]
            options = frame.grid_slaves(row=0)[0]
            modes = {w.cget("value"): w for w in options.winfo_children()}
            entry = frame.grid_slaves(row=2, column=0)[0]
            browse = frame.grid_slaves(row=2, column=1)[0]
            save = frame.grid_slaves(row=3, column=0)[0]
            open_pdf = frame.grid_slaves(row=3, column=1)[0]
            self.assertTrue(open_pdf.instate(["disabled"]))
            save.invoke()
            error.assert_called_once()
            pick_pdf.assert_not_called()
            browse.invoke()
            self.assertEqual(entry.get(), str(start))
            pick_folder.assert_not_called()
            for mode in ("all", "flat"):
                modes[mode].invoke()
                browse.invoke()
                self.assertEqual(entry.get(), str(root))
                save.invoke()
            self.assertEqual(pick_folder.call_count, 2)
            self.assertFalse(last_mode_file().exists())
            modes["links"].invoke()
            self.assertEqual(entry.get(), str(start))
            pick_pdf.return_value = str(root / "結果.pdf")
            task = pool.return_value.submit.return_value = Future()
            save.invoke()
            pick_file.assert_called_once()
            self.assertEqual(pick_pdf.call_args.kwargs["initialdir"], root)
            pool.return_value.submit.assert_called_once_with(convert, root, root / "結果.pdf", False, start)

            controls = (*modes.values(), entry, browse, save)
            _, finish, *args = after.call_args.args
            finish(*args)  # まだ変換中
            self.assertTrue(all(w.instate(["disabled"]) for w in controls))
            self.assertTrue(open_pdf.instate(["disabled"]))
            modes["flat"].invoke()
            entry.delete(0, "end")
            browse.invoke()
            save.invoke()
            self.assertEqual(entry.get(), str(start))
            self.assertTrue(modes["links"].instate(["selected"]))
            pick_file.assert_called_once()
            pool.return_value.submit.assert_called_once()

            (root / "結果.pdf").touch()
            task.set_result((1, []))
            finish(*args)
            self.assertEqual(last_mode_file().read_text(encoding="utf-8"), "links")
            self.assertTrue(all(w.instate(["!disabled"]) for w in controls))
            self.assertTrue(open_pdf.instate(["!disabled"]))
            startfile.assert_not_called()
            open_pdf.invoke()
            startfile.assert_called_once_with(root / "結果.pdf")
            startfile.reset_mock()
            pick_pdf.return_value = ""
            save.invoke()
            self.assertTrue(open_pdf.instate(["!disabled"]))

            error.reset_mock()
            modes["flat"].invoke()
            pick_pdf.return_value = str(root / "確認用 ①.pdf")
            task = pool.return_value.submit.return_value = Future()
            save.invoke()
            self.assertTrue(all(w.instate(["disabled"]) for w in controls))
            self.assertTrue(open_pdf.instate(["disabled"]))
            task.set_exception(OSError("保存失敗"))
            _, finish, *args = after.call_args.args
            finish(*args)
            error.assert_called_once_with("変換エラー", "保存失敗")
            self.assertEqual(load_last_mode(), "links")
            self.assertTrue(all(w.instate(["!disabled"]) for w in controls))
            self.assertTrue(open_pdf.instate(["disabled"]))
            open_pdf.invoke()
            startfile.assert_not_called()

            modes["single"].invoke()
            self.assertEqual(entry.get(), str(start))
            browse.invoke()
            self.assertEqual(pick_file.call_count, 2)
            task = pool.return_value.submit.return_value = Future()
            save.invoke()
            self.assertEqual(pick_pdf.call_args.kwargs["initialdir"], root)
            self.assertEqual(pick_pdf.call_args.kwargs["initialfile"], "目次.pdf")
            output = root / "確認用 ①.pdf"
            pool.return_value.submit.assert_called_with(convert, start, output, False, None)
            output.touch()
            task.set_result((1, ["画像なし"]))
            _, finish, *args = after.call_args.args
            finish(*args)
            self.assertEqual(last_mode_file().read_text(encoding="utf-8"), "single")
            error.reset_mock()
            startfile.side_effect = OSError("起動失敗")
            open_pdf.invoke()
            error.assert_called_once()
            self.assertIn("起動失敗", error.call_args.args[1])
            startfile.side_effect = None
            startfile.reset_mock()
            open_pdf.invoke()
            startfile.assert_called_once_with(output)
            error.reset_mock()
            output.unlink()
            open_pdf.invoke()
            error.assert_called_once()
            self.assertIn("見つかりません", error.call_args.args[1])
            self.assertTrue(open_pdf.instate(["disabled"]))
            startfile.assert_called_once_with(output)

            error.reset_mock()
            modes["flat"].invoke()
            task = pool.return_value.submit.return_value = Future()
            save.invoke()
            task.set_result((1, []))
            _, finish, *args = after.call_args.args
            with patch("src.md_to_pdf.save_last_mode", side_effect=PermissionError):
                finish(*args)
            error.assert_not_called()
            self.assertEqual(load_last_mode(), "single")
            self.assertIn("警告 1 件", frame.grid_slaves(row=4)[0].cget("text"))


@unittest.skipUnless(sys.platform == "win32", "Windows の DPI 設定")
class WindowsDpiTests(unittest.TestCase):
    def test_window_scaling(self):
        import ctypes
        from unittest.mock import patch

        user32 = ctypes.windll.user32
        if not hasattr(user32, "SetProcessDpiAwarenessContext"):
            self.skipTest("モニターごとの DPI 設定に非対応")
        enable_windows_dpi()
        import tkinter as tk
        from tkinter import font, ttk

        window = tk.Tk()
        window.withdraw()
        self.addCleanup(window.destroy)
        track_window_dpi(window)
        hwnd = ctypes.c_void_p(window.winfo_id())
        context = user32.GetWindowDpiAwarenessContext(hwnd)
        self.assertTrue(user32.AreDpiAwarenessContextsEqual(context, ctypes.c_void_p(-4)))
        self.assertAlmostEqual(window.winfo_fpixels("1i"), user32.GetDpiForWindow(hwnd), delta=1)
        button = ttk.Button(window, text="PDF に保存…")
        button.pack()
        sizes = []
        for dpi in (96, 120, 144, 192, 96):
            with patch.object(user32, "GetDpiForWindow", return_value=dpi):
                window.event_generate("<Configure>")
                window.update_idletasks()
                self.assertAlmostEqual(window.winfo_fpixels("1i"), dpi, delta=1)
                sizes.append((button.winfo_reqwidth(), font.nametofont("TkTextFont").metrics("linespace")))
        for widths_or_heights in zip(*sizes):
            self.assertEqual(widths_or_heights[0], widths_or_heights[-1])
            self.assertEqual(list(widths_or_heights[:-1]), sorted(set(widths_or_heights)))


class MarkdownPdfTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()

    def write(self, name, body):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8-sig")
        return path

    def test_order_and_scope(self):
        self.write("10.MD", "Ten")
        self.write("2.md", "Two")
        self.write("sub/a.markdown", "Sub")
        self.write(".venv/skip.md", "Skip")
        self.assertEqual([c.title for c in collect(self.root)], ["2", "10", "a"])
        self.assertEqual([c.title for c in collect(self.root, flat=True)], ["2", "10"])

    @unittest.skipUnless(sys.platform == "win32", "Windows のバッチファイル")
    def test_batch_relative_paths_from_another_folder(self):
        project = Path(__file__).resolve().parents[1]
        if not (project / ".venv/Scripts/python.exe").is_file():
            self.skipTest("プロジェクトの仮想環境が必要です")
        self.write("入力 文書/案内.md", "# 案内")
        result = subprocess.run(
            [str(project / "Markdown-PDF.bat"), "入力 文書", "--start", "案内.md",
             "-o", "出力/結果 1.pdf"],
            cwd=self.root, stdin=subprocess.DEVNULL, capture_output=True, timeout=90,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(PdfReader(self.root / "出力/結果 1.pdf").pages), 2)

    def test_natural_order_with_unicode_digits(self):
        names = ["1²2.md", "２.md", "１０.md", "2026①01.md"]
        for name in reversed(names):
            self.write(name, "# 本文")
        self.assertEqual([c.path.name for c in collect(self.root)], names)

    def test_link_order_with_unlinked_circled_digit(self):
        start = self.write("index.md", "[本文](body.md)")
        body = self.write("body.md", "# 本文")
        self.write("2026①01.md", "# 対象外")
        self.assertEqual([c.path for c in collect(self.root, start=start)], [start, body])

    def test_folder_read_error_preserves_output(self):
        from unittest.mock import patch

        start = self.write("index.md", "[本文](sub/body.md)")
        blocked = self.write("sub/body.md", "# 本文").parent
        output = self.root / "result.pdf"
        original = b"%PDF-original"
        output.write_bytes(original)
        scandir = os.scandir

        def deny_subfolder(path):
            if Path(path) == blocked:
                raise PermissionError(13, "Access denied", str(blocked))
            return scandir(path)

        with (
            patch("os.scandir", side_effect=deny_subfolder),
            patch("src.md_to_pdf.print_pdf", return_value=(b"%PDF-incomplete", [])) as render,
        ):
            for first in (None, start):
                with self.subTest(start=first):
                    with self.assertRaises(OSError) as error:
                        convert(self.root, output, start=first)
                    self.assertIn(str(blocked), str(error.exception))
                    self.assertEqual(output.read_bytes(), original)
            render.assert_not_called()
            self.assertEqual([c.path for c in collect(self.root, flat=True)], [start])

    def test_links_and_cycles(self):
        start = self.write("index.md", "[B](b.md) [A](a.md) [B](b.md)")
        self.write("b.md", "[Index](index.md) [C](sub/c.md)")
        self.write("sub/c.md", "[B](../b.md)")
        self.write("a.md", "A")
        (self.root / "unused.md").write_bytes(b"\xff")
        chapters = collect(self.root, start=start)
        self.assertEqual([c.title for c in chapters], ["index", "b", "c", "a"])
        self.assertFalse(any(c.warnings for c in chapters))

    def test_heading_links_and_warnings(self):
        self.write("文 書.md", "# 文書\n## A B\n## A B\n\n[再掲](#a-b-1)")
        self.write("案内.md", "[本文](文%20書.md#A%20B) [不明](文%20書.md#不明) "
                            "[対象外](../other.md) \x60[例](missing.md)\x60")
        chapters = collect(self.root)
        doc = next(c for c in chapters if c.title == "文書")
        index = next(c for c in chapters if c.title == "案内")
        html = build_html(self.root, chapters)
        self.assertIn(f'href="#{doc.anchor}-h2"', html)
        self.assertIn(f'href="#{doc.anchor}-h3"', html)
        self.assertEqual(len(index.warnings), 2)
        self.assertFalse(doc.warnings)

    def test_images(self):
        self.write("a.md", "![図](img/図.svg) ![外部](https://example.org/test.png)")
        self.write("img/図.svg", '<svg xmlns="http://www.w3.org/2000/svg"/>')
        chapters = collect(self.root)
        html = build_html(self.root, chapters)
        self.assertIn("data:image/svg+xml;base64,", html)
        self.assertNotIn("example.org", html)
        self.assertEqual(len(chapters[0].warnings), 1)

    def test_img_tag_uses_local_images_only(self):
        self.write("画像/a & b.svg", '<svg xmlns="http://www.w3.org/2000/svg"/>')
        self.write("doc.md", """<IMG src='画像/a &amp; b.svg' alt="A &amp; B" title="図" width=80 height="40"
 style="display:none" onload="bad()" srcset="other.png" />

<img src="https://example.org/remote.png">
<img src="../outside.png">
<strong>文字</strong>

`<img src="sample.png">`

```html
<img src="example.png">
```
""")
        chapters = collect(self.root)
        body = build_html(self.root, chapters).split("<body>")[1]
        self.assertEqual(body.count("<img "), 1)
        self.assertIn("data:image/svg+xml;base64,", body)
        for attr in ('alt="A &amp; B"', 'title="図"', 'width="80"', 'height="40"'):
            self.assertIn(attr, body)
        for attr in ("onload=", "style=", "srcset=", "example.org"):
            self.assertNotIn(attr, body)
        self.assertIn("&lt;strong&gt;文字&lt;/strong&gt;", body)
        self.assertEqual(body.count("&lt;img "), 2)
        self.assertEqual(len(chapters[0].warnings), 2)

    def test_single_document_pdf(self):
        from unittest.mock import patch

        doc = self.write("one.markdown", """# Start

[A](#end) [B](./one.markdown#end) [**Other**](two.md) [Skip](../other.MD#part)
[Web](https://example.org/)

![Markdown](photo.png) [<img src="icon.png" width="24" alt="HTML">](two.md)

## End
""")
        (self.root / "two.md").write_bytes(b"\xff")
        assets = Path(__file__).resolve().parents[1] / "src/assets"
        (self.root / "icon.png").write_bytes((assets / "Markdown-PDF.png").read_bytes())
        # Markdown画像とHTML画像が両方PDFに入ることを、別々のPNGで検証する。
        (self.root / "photo.png").write_bytes(base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAEklEQVR4nGM4I8ggeIaBAUIBABn0A3VIChFKAAAAAElFTkSuQmCC"))
        output = self.root / "one.pdf"
        with patch("src.md_to_pdf.collect", side_effect=AssertionError("フォルダを走査しました")):
            self.assertEqual(convert(doc, output), (1, []))
        pdf = PdfReader(output)
        self.assertEqual(len(pdf.pages), 1)
        page = pdf.pages[0]
        text = page.extract_text()
        self.assertNotIn("CONTENTS", text)
        self.assertIn("Other", text)
        self.assertIn("Skip", text)
        links = [ref.get_object() for ref in page["/Annots"]]
        self.assertEqual(sorted(str(a["/Dest"]) for a in links if "/Dest" in a),
                         ["/doc0-h2", "/doc0-h2"])
        self.assertEqual([a["/A"]["/URI"] for a in links if "/A" in a], ["https://example.org/"])
        images = page["/Resources"]["/XObject"].values()
        self.assertEqual(sum(obj.get_object()["/Subtype"] == "/Image" for obj in images), 2)

    def test_single_file_cli_and_invalid_options(self):
        from unittest.mock import patch
        from src.md_to_pdf import main

        doc = self.write("文 書.md", "# 文書")
        with patch.object(sys, "argv", ["md_to_pdf.py", str(doc)]), patch(
            "src.md_to_pdf.print_pdf", return_value=(b"pdf", [])
        ), patch("builtins.print"):
            main()
        self.assertEqual(doc.with_suffix(".pdf").read_bytes(), b"pdf")
        for args in ({"flat": True}, {"start": doc}):
            with self.assertRaises(ValueError):
                convert(doc, self.root / "out.pdf", **args)
        with self.assertRaises(ValueError):
            convert(self.write("note.txt", "text"), self.root / "out.pdf")

    def test_broken_images_warn_and_show_fallback_in_pdf(self):
        self.write("a.md", "![正常](ok.svg)")
        self.write("ok.svg", '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>')
        self.write("sub/b.md", "![地図](壊れた%20図.png)\n\n![](empty.jpg)\n\nここまで")
        self.write("sub/壊れた 図.png", "not a PNG")
        (self.root / "sub/empty.jpg").write_bytes(b"")
        output = self.root / "結果.pdf"
        count, warnings = convert(self.root, output)
        self.assertEqual(count, 2)
        self.assertEqual(warnings, [
            f"{Path('sub/b.md')}  画像を読み込めませんでした  壊れた 図.png",
            f"{Path('sub/b.md')}  画像を読み込めませんでした  empty.jpg",
        ])
        pdf = PdfReader(output)
        self.assertNotIn("［画像：", pdf.pages[1].extract_text())
        text = pdf.pages[2].extract_text()
        self.assertIn("［画像：地図］", text)
        self.assertIn("［画像：empty.jpg］", text)
        self.assertIn("ここまで", text)

    def test_exe_print_css(self):
        from unittest.mock import patch

        exe = self.root / "app" / "MarkdownPDF.exe"
        exe.parent.mkdir()
        self.write("print.css", "/* 入力フォルダ */")
        standard = build_html(self.root, [])
        self.assertNotIn("入力フォルダ", standard)
        with patch.object(sys, "executable", str(exe)), patch.object(sys, "frozen", True, create=True):
            self.assertEqual(build_html(self.root, []), standard)
            css = self.write("app/print.css", "body { color: red; }")
            self.assertIn("<style>body { color: red; }</style>", build_html(self.root, []))
            css.write_text("/* </STYLE> */ body { color: blue; }", encoding="utf-8")
            html = build_html(self.root, [])
            self.assertIn("color: blue", html)
            self.assertEqual(html.lower().count("</style>"), 1)
            css.write_bytes(b"\xff")
            with self.assertRaisesRegex(ValueError, "UTF-8"):
                build_html(self.root, [])
            css.unlink()
            self.assertEqual(build_html(self.root, []), standard)
            self.write("app/print.css", "/* EXE専用 */")
        with patch.object(sys, "executable", str(exe)):
            self.assertEqual(build_html(self.root, []), standard)

    def test_empty_and_invalid_output(self):
        with self.assertRaises(ValueError):
            collect(self.root)
        path = self.write("test.md", "Original")
        with self.assertRaises(ValueError):
            convert(self.root, path)
        self.assertEqual(path.read_text(encoding="utf-8-sig"), "Original")

    def test_pdf_destinations(self):
        self.write("1.md", "# 案内\n\n[次へ](sub/2.md#詳細) [外部](https://example.org/)")
        self.write("sub/2.md", "# 内容\n\n## 詳細\n\n[戻る](../1.md)")
        output = self.root / "結果.pdf"
        self.assertEqual(convert(self.root, output), (2, []))
        pdf = PdfReader(output)
        self.assertEqual(len(pdf.pages), 3)
        self.assertTrue(pdf.outline)
        targets = []
        external = []
        for page in pdf.pages:
            destinations = []
            for ref in page.get("/Annots", []):
                link = ref.get_object()
                if "/Dest" in link:
                    dest = pdf.named_destinations[link["/Dest"]]
                    destinations.append(pdf.get_destination_page_number(dest))
                elif "/A" in link:
                    external.append(link["/A"]["/URI"])
            targets.append(sorted(destinations))
        self.assertEqual(targets, [[1, 2], [0, 2], [0, 1]])
        self.assertEqual(external, ["https://example.org/"])
        self.assertIn("/doc1-h2", pdf.named_destinations)


if __name__ == "__main__":
    unittest.main()

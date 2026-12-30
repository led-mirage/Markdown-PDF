"""Windows版のビルドに使うPythonとTkinterを確認する。"""

import platform
import sys
from pathlib import Path


def main():
    version_file = Path(__file__).resolve().parents[1] / ".python-version"
    recommended = version_file.read_text(encoding="utf-8-sig").strip()
    series = recommended.rsplit(".", 1)[0]
    actual = platform.python_version()
    if not actual.startswith(series + "."):
        sys.exit(f"Expected Python {series}.x, found {actual} ({sys.executable}).")
    # 新規作成時も、警告はビルドに使う仮想環境の確認時に一度だけ出す。
    if actual != recommended and "--bootstrap" not in sys.argv[1:]:
        print(f"Warning: building with Python {actual} ({sys.executable}). "
              f"Recommended version: {recommended}. Check THIRD_PARTY_NOTICES.md before release.",
              file=sys.stderr)
    try:
        import tkinter
    except ImportError as exc:
        sys.exit(f"Tkinter is required to build Markdown-PDF: {exc}")


if __name__ == "__main__":
    main()

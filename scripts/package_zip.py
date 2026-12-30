"""ビルド済みのWindows版と配布用文書を1つのZIPにまとめる。"""

import re
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile

import pefile


ROOT = Path(__file__).resolve().parents[1]
EXE = ROOT / "dist" / "MarkdownPDF.exe"
SAMPLES = (
    "サンプル/01-案内.md",
    "サンプル/コース/02-川沿い.md",
    "サンプル/変換例.pdf",
)


def product_version():
    with pefile.PE(str(EXE), fast_load=True) as pe:
        if pe.FILE_HEADER.Machine != pefile.MACHINE_TYPE["IMAGE_FILE_MACHINE_AMD64"]:
            raise ValueError("Windows x64 用の EXE を指定してください。")
        pe.parse_data_directories(
            directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_RESOURCE"]]
        )
        for group in getattr(pe, "FileInfo", []):
            for info in group:
                for table in getattr(info, "StringTable", []):
                    version = table.entries.get(b"ProductVersion", b"")
                    if re.fullmatch(rb"[0-9]+(?:\.[0-9]+){2,3}", version):
                        return version.decode("ascii")
    raise ValueError("EXE の製品バージョンを取得できません。")


def package():
    version = product_version()
    output = EXE.with_name(f"Markdown-PDF-v{version}-win64.zip")
    notices = (ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
    # 告知から参照される原文が欠けていれば、既存のZIPを置き換えない。
    licenses = sorted(set(re.findall(r"\]\((licenses/[^)]+)\)", notices)))
    if not licenses:
        raise ValueError("第三者ライセンスの参照がありません。")
    files = ["LICENSE", "THIRD_PARTY_NOTICES.md", *licenses, *SAMPLES]
    for name in files:
        path = ROOT / name
        if ".." in path.parts or not path.resolve().is_relative_to(ROOT) or not path.is_file():
            raise ValueError(f"配布ファイルを確認してください。 {name}")

    readme = (ROOT / "Readme.txt").read_text(encoding="utf-8-sig")
    readme = re.sub(r"\AMarkdown-PDF v[0-9.]+", f"Markdown-PDF v{version}", readme)
    readme_bytes = readme.replace("\n", "\r\n").encode("utf-8-sig")
    with NamedTemporaryFile(dir=output.parent, delete=False, suffix=".tmp") as tmp:
        temp = Path(tmp.name)
    try:
        with ZipFile(temp, "w", compression=ZIP_DEFLATED) as archive:
            archive.write(EXE, "Markdown-PDF/MarkdownPDF.exe")
            archive.writestr("Markdown-PDF/Readme.txt", readme_bytes)
            for css in ("print.css", "github.css"):
                archive.write(ROOT / "src" / "assets" / css, f"Markdown-PDF/css/{css}")
            for name in files:
                archive.write(ROOT / name, f"Markdown-PDF/{name}")
        temp.replace(output)
    finally:
        temp.unlink(missing_ok=True)
    print(f"Created {output}")


if __name__ == "__main__":
    try:
        package()
    except (OSError, ValueError, pefile.PEFormatError) as exc:
        sys.exit(f"パッケージ作成エラー　{exc}")

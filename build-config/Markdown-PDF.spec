import re
from pathlib import Path

from PyInstaller.utils.win32.versioninfo import (
    FixedFileInfo, StringFileInfo, StringStruct, StringTable,
    VarFileInfo, VarStruct, VSVersionInfo,
)

config = Path(SPECPATH)
src = config.parent / "src"
assets = src / "assets"
icon = assets / "Markdown-PDF.ico"
version_file = assets / "version.txt"
version = version_file.read_text(encoding="utf-8").strip()
if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
    raise ValueError(f"{version_file}: expected major.minor.patch")
file_version = (*map(int, version.split(".")), 0)
if max(file_version) > 65535:
    raise ValueError(f"{version_file}: each version component must be at most 65535")

version_info = VSVersionInfo(
    ffi=FixedFileInfo(filevers=file_version, prodvers=file_version),
    kids=[
        StringFileInfo([
            StringTable("041104B0", [
                StringStruct("CompanyName", "led-mirage"),
                StringStruct("FileDescription", "Markdown-PDF"),
                StringStruct("FileVersion", version),
                StringStruct("InternalName", "MarkdownPDF"),
                StringStruct("LegalCopyright", "Copyright (c) 2026 led-mirage"),
                StringStruct("OriginalFilename", "MarkdownPDF.exe"),
                StringStruct("ProductName", "Markdown-PDF"),
                StringStruct("ProductVersion", version),
            ]),
        ]),
        VarFileInfo([VarStruct("Translation", [1041, 1200])]),
    ],
)

a = Analysis(
    [str(src / "md_to_pdf.py")],
    datas=[
        (str(assets / "print.css"), "assets"),
        (str(icon), "assets"),
        (str(version_file), "assets"),
    ],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="MarkdownPDF",
    console=False,
    upx=False,
    icon=str(icon),
    version=version_info,
)

from pathlib import Path

config = Path(SPECPATH)
src = config.parent / "src"
assets = src / "assets"
icon = assets / "Markdown-PDF.ico"

a = Analysis(
    [str(src / "md_to_pdf.py")],
    datas=[
        (str(assets / "print.css"), "assets"),
        (str(icon), "assets"),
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
    version=str(config / "version_info.txt"),
)

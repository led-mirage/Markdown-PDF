# Third-Party Notices

Markdown-PDFのWindows版（`MarkdownPDF.exe` v1.1.0、x64）に含まれる第三者ソフトウェアの一覧です。バージョンは、配布用EXEとそのビルドに使用した環境で確認したものです。

Markdown-PDF本体には[MIT License](LICENSE)が適用されます。各コンポーネントの著作権表示、ライセンス条項、謝辞は、以下のリンクから[`licenses/`](licenses/)内の文書を参照してください。

## Pythonパッケージ

| ソフトウェア | バージョン | 用途 | ライセンスと告知 |
|---|---|---|---|
| [markdown-it-py](https://github.com/executablebooks/markdown-it-py) | 4.4.0 | Markdownの解析とHTMLへの変換 | [MIT](licenses/markdown-it-py/LICENSE)・[移植元のmarkdown-it](licenses/markdown-it-py/LICENSE.markdown-it) |
| [mdurl](https://github.com/executablebooks/mdurl) | 0.1.2 | リンク先のURLの解析 | [MIT・Node.js由来のコードの著作権表示](licenses/mdurl/LICENSE) |
| [Playwright for Python](https://github.com/microsoft/playwright-python) | 1.66.1 | ブラウザの操作とPDF出力 | [Apache-2.0](licenses/playwright/LICENSE) |
| [greenlet](https://github.com/python-greenlet/greenlet) | 3.5.6 | Playwrightの同期APIでの処理の切り替え | [MIT](licenses/greenlet/LICENSE)・[Stackless Python由来のコードに関するPSF-2.0](licenses/greenlet/LICENSE.PSF) |

## Playwrightのドライバー

Playwrightには、ブラウザを操作するドライバーと、その実行に使用するNode.jsが付属します。Microsoft EdgeおよびGoogle Chromeは利用者のPCにインストールされたものを使用します。ブラウザ本体はEXEに含まれていません。

| ソフトウェア | バージョン | ライセンスと告知 |
|---|---|---|
| [playwright-core](https://github.com/microsoft/playwright) | 1.66.1 | [Apache-2.0](licenses/playwright/core/LICENSE)・[NOTICE（Puppeteer由来のコードを含む）](licenses/playwright/core/NOTICE)・[第三者ソフトウェアの告知](licenses/playwright/core/ThirdPartyNotices.txt) |
| [Node.js](https://nodejs.org/) | 26.15.1 | [MITおよびNode.jsに含まれる第三者ソフトウェアのライセンス](licenses/nodejs/LICENSE) |

ドライバーに組み込まれたライブラリごとの著作権表示とライセンスは、Playwright付属の次の文書に収録されています。

- [serverRegistry.js.LICENSE](licenses/playwright/core/lib/serverRegistry.js.LICENSE) — chokidar、readdirp
- [utilsBundle.js.LICENSE](licenses/playwright/core/lib/utilsBundle.js.LICENSE) — JavaScriptユーティリティに含まれるnpmパッケージ
- [webp_codec.LICENSE](licenses/playwright/core/lib/webp_codec.LICENSE) — libwebp、Emscripten

## PythonとWindowsの実行環境

Windows版には、CPython 3.14.11（Windows x64）の実行に必要なファイルと標準ライブラリの一部を同梱しています。Markdown-PDF独自の変更はPython本体に加えていません。

- [Python 3.14.11 Windows版のライセンス全文](licenses/python/LICENSE.txt) — PSF License Version 2、過去のライセンス、Windows版の追加条件、同梱ライブラリの条項
- [Pythonに組み込まれたソフトウェアのライセンスと謝辞](licenses/python/ACKNOWLEDGEMENTS.txt) — Python 3.14.11付属の[公式ドキュメントの該当節](https://docs.python.org/3.14/license.html#licenses-and-acknowledgements-for-incorporated-software)をテキスト化したもの。Python全体を対象とし、このEXEで使用しない項目も含みます。

主な同梱ライブラリのバージョンは、EXE内のファイル、Pythonの実行環境、および[CPython 3.14.11のWindowsビルド設定](https://github.com/python/cpython/blob/v3.14.11/PCbuild/get_externals.bat)に基づきます。

| ソフトウェア | バージョン | ライセンスと告知 |
|---|---|---|
| Tcl / Tk | 9.0.5 | [Tcl](licenses/python/tcl-license.terms)・[Tk](licenses/python/tk-license.terms) |
| [LibTomMath](https://github.com/python/cpython-source-deps/blob/tcl-9.0.5.0/libtommath/LICENSE) | Tcl 9.0.5付属 | [The LibTom license](licenses/python/libtommath-LICENSE.txt) |
| Microsoft Visual C++ Runtime | 14.51.36247.0 | [Windows版Pythonの追加条件](licenses/python/LICENSE.txt)（Additional Conditions for this Windows binary build） |
| OpenSSL | 3.5.10 | [Apache-2.0](licenses/python/LICENSE.txt)・Copyright 1998-2026 The OpenSSL Authors. All rights reserved. |
| libffi | 3.4.4 | [Python配布物に収録されたlibffiのライセンス](licenses/python/LICENSE.txt) |
| bzip2 / libbzip2 | 1.0.8 | [Python配布物に収録されたbzip2のライセンス](licenses/python/LICENSE.txt) |
| [Expat](https://github.com/libexpat/libexpat/blob/R_2_11_0/expat/COPYING) | 2.11.0 | [MIT](licenses/python/expat-COPYING.txt) |
| [mpdecimal](https://github.com/python/cpython-source-deps/blob/mpdecimal-4.0.0/COPYRIGHT.txt) | 4.0.0 | [BSD-2-Clause](licenses/python/mpdecimal-COPYRIGHT.txt) |
| [XZ Utils](https://github.com/python/cpython-source-deps/blob/xz-5.2.5/COPYING) のliblzma | 5.2.5 | [liblzmaのパブリックドメイン表記](licenses/python/xz-COPYING.txt) |
| [zlib-ng](https://github.com/python/cpython-source-deps/blob/zlib-ng-2.2.5/LICENSE.md)（Pythonの`zlib`モジュール） | 2.2.5 | [zlib License](licenses/python/zlib-ng-LICENSE.md) |
| [zlib](https://github.com/madler/zlib/blob/v1.4/LICENSE)（`zlib1.dll`） | 1.4 | [zlib License](licenses/python/zlib-LICENSE.txt) |
| Zstandard | 1.6.0 | [BSD-3-Clause](licenses/python/LICENSE.txt)・[Pythonバインディングのライセンス](licenses/python/ACKNOWLEDGEMENTS.txt) |

## PyInstaller

Windows版は[PyInstaller](https://pyinstaller.org/en/stable/license.html) 6.22.3で作成しました。EXEには起動用のブートローダーと実行時フックが含まれます。GPL v2以降の条項、ブートローダーの例外規定、実行時フックに適用されるApache License 2.0については、[COPYING.txt](licenses/pyinstaller/COPYING.txt)を参照してください。

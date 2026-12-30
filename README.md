# <img src="src/assets/Markdown-PDF.png" width="36" alt=""> Markdown-PDF

Markdown-PDFは、MarkdownファイルをPDFに変換するWindowsアプリケーションです。1ファイルだけの変換にも、複数ファイルを目次付きのPDFにまとめる用途にも使えます。

Tkinter製のGUIとCLIの両方を利用できます。ファイル間のリンクや見出しへのリンクは、変換後もPDF内でたどれます。

[**Windows版 v1.0.0 をダウンロード（x64・ZIP）**](https://github.com/led-mirage/Markdown-PDF/releases/download/v1.0.0/Markdown-PDF-v1.0.0-win64.zip)

ZIPを展開し、`Markdown-PDF`フォルダ内の`MarkdownPDF.exe`をダブルクリックして起動します。PDFの出力にはMicrosoft EdgeまたはGoogle Chromeが必要です。

![Markdown-PDF GUI](docs/images/markdown-pdf-gui.png)

[変換例のPDF](サンプル/変換例.pdf)では、目次から「散歩のしおり」を開き、「途中の休憩場所にジャンプ」をクリックすると、別のファイルにある「休憩場所」の見出しへ移動できます。

## 主な機能

- 指定したMarkdownファイルだけを、目次ページを付けずにPDF化
- 複数のMarkdownファイルを1つのA4サイズのPDFに結合
- 開始ファイルからリンクをたどり、重複を除いて収録
- フォルダ直下のみ、またはサブフォルダを含む一括変換
- クリックできる目次、PDFのしおり、ページ番号の自動生成
- ファイルごとの改ページと「目次へ戻る」リンクの追加
- ファイル間のリンク、見出しへのリンク、外部リンクの維持
- 表、引用、コードブロック、ローカル画像の出力
- リンク先が見つからない場合や画像を表示できない場合の警告表示
- Windowsのディスプレイごとの拡大率に対応

## 動作要件

Windows版の`MarkdownPDF.exe`はPythonのインストールなしで利用できます。  
ソースコードから実行する場合は、次の環境が必要です。

- Python 3.14系（3.14.11推奨、Windows x64、Tkinterを含む）
- [`requirements.txt`](requirements.txt)に記載のPythonパッケージ

どちらの場合も、PDFの出力にはMicrosoft EdgeまたはGoogle Chromeを使用します。ブラウザはEXEに含まれていません。

入力ファイルはUTF-8で保存した`.md`または`.markdown`に対応しています。BOM付きのUTF-8も読み込めます。

## セキュリティソフトによる警告について

Windows版はPyInstallerで作成した未署名の単一ファイルEXEです。ダウンロードしたEXEの起動時に、[Microsoft Defender SmartScreen](https://learn.microsoft.com/ja-jp/windows/apps/package-and-deploy/smartscreen-reputation)が警告を表示する場合があります。

警告が表示された場合は、ファイルの入手元を確認してください。入手元を信頼できない場合はEXEを実行しないでください。[ソースコード](src/md_to_pdf.py)を確認したうえで、[自分でEXEをビルド](#windows-exeのビルド)することもできます。

Windows版の実行ファイル（`MarkdownPDF.exe`）の検査結果は、バージョンごとにVirusTotalで確認できます。

- [v1.1.0 の検査結果](https://www.virustotal.com/gui/file/4a0cac6bc4965d50a7c16f734f9935092e0d5a81c49bc9fa15b7b47e303134d7/detection)
- [v1.0.0 の検査結果](https://www.virustotal.com/gui/file/147f698836beae59457026f7dfde82adab57f5a6dc81a14b8db0acadc5a8614e/detection)

検査結果はファイルの安全性を保証するものではありません。

## セットアップ

開発・テスト・Windows版のビルドには、[`.python-version`](.python-version)で指定したPython 3.14.11を推奨します。プロジェクトのルートフォルダでPowerShellを開き、`python --version`で3.14系であることを確認してから、仮想環境を作成します。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

[`Markdown-PDF.bat`](Markdown-PDF.bat)をダブルクリックしても起動できます。`.venv`がない場合はWindowsのPythonランチャー（`py -3`）で仮想環境を作成します。複数のPythonをインストールしている場合は、上記の手順で先に3.14系の仮想環境を作成してください。

## GUI

Windows版は`MarkdownPDF.exe`をダブルクリックして起動します。タイトルバーにアプリ名とバージョン（例：`Markdown-PDF v1.1.0`）が表示されます。

ソースコードからは、仮想環境を有効にして次のコマンドで起動します。

```powershell
python .\src\md_to_pdf.py
```

1. 「収録するファイル」で収録方法を選択します。
2. 「参照…」をクリックします。「指定ファイルのみ」とリンク順ではMarkdownファイルを、それ以外ではフォルダを選択します。
3. 「PDF に保存…」をクリックし、保存先とファイル名を指定します。
4. v1.1.0以降では、保存後に「PDF を開く」をクリックすると、作成したPDFが既定のPDFビューアーで開きます。

変換中は収録方法、入力欄、各ボタンを操作できません。変換が完了すると、画面下部に収録したファイル数、保存先、警告が表示されます。変換に失敗した場合も、入力内容を修正して再試行できます。

初回は「開始ファイルからリンクをたどる」が選ばれます。リンク順を試すには、[`サンプル\01-案内.md`](サンプル/01-案内.md)を選択してください。開始ファイルのあるフォルダが自動的に入力フォルダになります。

次回の起動時には、最後にGUIでPDFの保存に成功したときの収録方法が選ばれます。保存をキャンセルした場合や変換に失敗した場合、記憶した収録方法は変わりません。CLIでの変換には影響しません。

Windowsでは収録方法をユーザーごとに `%LOCALAPPDATA%\Markdown-PDF\last-mode.txt` に保存します。入力ファイルや保存先のパスは記録しません。初期設定に戻すには、アプリを終了してこのファイルを削除してください。

## CLI

仮想環境を有効にして、Markdownファイルまたは入力フォルダを指定します。

1ファイルだけを変換するには、ファイルのパスを直接渡します。

```powershell
python .\src\md_to_pdf.py ".\サンプル\01-案内.md"
```

この例では `サンプル\01-案内.pdf` を作成します。`-o` で出力先を指定できます。`--flat` と `--start` はフォルダを指定した場合にだけ使用できます。

フォルダをまとめて変換するには、次のように実行します。

```powershell
python .\src\md_to_pdf.py ".\サンプル"
```

入力フォルダだけを指定すると、サブフォルダも含めてすべてのMarkdownファイルを収録します。出力先を省略した場合は、入力フォルダ内に「フォルダ名.pdf」を作成します。上の例では`サンプル\サンプル.pdf`が生成されます。

**同名のPDFがある場合、CLIでは確認なしで上書きします。**

出力先や収録方法を指定する場合は、次のように実行します。

```powershell
python .\src\md_to_pdf.py ".\サンプル" -o ".\まとめ.pdf"
python .\src\md_to_pdf.py ".\サンプル" --flat -o ".\直下のみ.pdf"
python .\src\md_to_pdf.py ".\サンプル" --start "01-案内.md" -o ".\リンク順.pdf"
```

`--start`の相対パスは入力フォルダを基準にします。`--flat`と`--start`は同時に指定できません。

上の例で`--flat`を指定すると、サブフォルダにある`コース\02-川沿い.md`は収録されません。そのファイルへのリンクは警告に表示されます。

バッチファイルにも同じ引数を渡せます。入力ファイル、入力フォルダ、`-o` の相対パスは、バッチを実行したときの作業フォルダが基準です。`--start` は入力フォルダを基準にします。

```powershell
.\Markdown-PDF.bat ".\サンプル" --start "01-案内.md" -o ".\リンク順.pdf"
```

利用可能なオプションは次のコマンドで確認できます。

```powershell
python .\src\md_to_pdf.py --help
```

## 収録方法

| GUI表示 | CLIでの指定 | 収録範囲 | 並び順 |
|---|---|---|---|
| 指定ファイルのみ | ファイルのパス | 選択したMarkdownファイルだけ | — |
| サブフォルダも含めてすべて | フォルダのパス | 入力フォルダとその配下 | 相対パス順 |
| フォルダ直下のみ | `--flat` | 入力フォルダの直下 | ファイル名順 |
| 開始ファイルからリンクをたどる | `--start ファイル名` | 開始ファイルと、そこからリンクで到達できるファイル | リンクの登場順 |

「指定ファイルのみ」ではフォルダを走査せず、目次ページや章番号、「目次へ戻る」を付けずに本文から始めます。`[詳細](#詳細)` など同じファイル内のリンクは有効です。別のMarkdownへのリンクは、警告を出さずに表示名だけを残します。画像の基準は選択したファイルのあるフォルダです。

パス順とファイル名順では、`2.md`が`10.md`より先に並びます。

リンク順では、リンク先のファイルにあるリンクを先にたどります。たとえば、AからB、Cの順にリンクし、BからDにリンクしている場合、収録順はA → B → D → Cです。DからAに戻るリンクがあっても、Aは一度だけ収録されます。

フォルダの検索時は、名前がドットで始まるファイルやフォルダ、`node_modules`、シンボリックリンク、ジャンクションを除外します。

ファイルの検索中にフォルダを読み取れない場合は、変換を中止し、既存のPDFを上書きしません。リンク順でも、最初に入力フォルダ配下を検索します。エラーに表示されたフォルダのアクセス権を確認してください。直下のファイルだけでよい場合は「フォルダ直下のみ」（`--flat`）を選べます。

## リンクと画像

通常のMarkdown記法でファイルや見出しを指定します。

```markdown
[コースの全体を見る](コース/02-川沿い.md)
[途中の休憩場所にジャンプ](コース/02-川沿い.md#休憩場所)
[持ち物を確認する](#持ち物)
[参考資料](参考%20資料.md)
![地図](画像/地図.png)
<img src="画像/地図.png" alt="地図" width="320">
```

- 見出しは、見出しの文字列や、英字を小文字にして記号を取り除き、空白をハイフンに置き換えた名前で指定できます。同名の見出しが複数ある場合は、2つ目に`-1`、3つ目に`-2`を付けます。
- 見出しが見つからない場合は、該当ファイルの先頭にリンクします。ファイルが存在しない場合や収録範囲外の場合は、リンクの表示名だけを残します。
- HTTP、HTTPS、メールのリンクは外部リンクとして残ります。
- 入力フォルダ内のPNG、JPEG、GIF、WebP、BMP、SVG画像を埋め込めます。外部画像は取得しません。
- 画像が見つからない場合や、破損などでブラウザが画像を表示できない場合は、警告を出して変換を続けます。PDFには画像の代替テキスト（指定がなければ画像のパス）を「［画像：地図］」のように表示します。
- どの収録方法でも `<img>` でローカル画像を埋め込めます。`src`、`alt`、`title`、`width`、`height` に対応し、幅と高さは整数または整数のパーセントで指定できます。その他の属性は無視します。
- `<img>` 以外のHTMLタグやWikiリンクはテキストとして扱います。コード内の `<img>` もそのまま表示します。

## PDFのデザイン

### Windows版でカスタムCSSを使う

ZIPを展開した直後は、EXE内蔵の標準デザインを使用します。変更するには、次の手順でCSSを用意します。

1. 標準デザインを編集する場合は `css\print.css`、GitHub風にする場合は `css\github.css` をコピーします。
2. `MarkdownPDF.exe` と同じフォルダに貼り付け、ファイル名を `print.css` にします。自作のCSSもUTF-8で保存して使えます。
3. もう一度PDFを作成します。CSSは変換のたびに読み込むため、アプリの再起動や再ビルドは不要です。

外部の `print.css` は内蔵CSS全体を置き換えます。標準デザインに戻すには、EXEと同じフォルダの `print.css` を別名にするか、別の場所に移動してください。仕上がりは[標準のサンプルPDF](サンプル/変換例.pdf)と[GitHub風のサンプルPDF](サンプル/GitHub風.pdf)で確認できます。

### ソースコードから実行する場合

[`src/assets/print.css`](src/assets/print.css) を編集して再度変換します。GitHub風にする場合は、元のファイルをバックアップしてから [`github.css`](src/assets/github.css) の内容で置き換えてください。

## テスト

テスト用の依存パッケージをインストールし、次のコマンドで実行します。

```powershell
python -m pip install "pypdf>=6,<7"
python -m unittest discover -s tests -v
```

## Windows EXEのビルド

Windows版のビルドにはPython 3.14系（Windows x64、Tkinterを含む）を使用します。既存の仮想環境は`.\.venv\Scripts\python.exe --version`でバージョンを確認できます。プロジェクトのルートフォルダで次のコマンドを実行します。

```powershell
.\scripts\build.bat
```

[`scripts/build.bat`](scripts/build.bat)はプロジェクトの`.venv`を使用します。仮想環境がなければ`py -3`（`py`がない場合は`python`）で作成します。仮想環境を事前に有効にする必要はありません。

Python 3.14系で、推奨版の3.14.11とパッチ番号だけが異なる場合は、警告を表示してビルドを続けます。3.14系以外の場合やTkinterを読み込めない場合は、依存パッケージのインストール前に停止します。既存の`.venv`は自動で作り直しません。

確認後、[`requirements-build.txt`](requirements-build.txt)の依存パッケージをインストールし、PyInstallerを実行します。

[`build-config/Markdown-PDF.spec`](build-config/Markdown-PDF.spec)の設定に従って、次のファイルが生成されます。

- `dist\MarkdownPDF.exe`（コンソールを表示しないWindows向けGUI版）

アプリのバージョンは[`src/assets/version.txt`](src/assets/version.txt)に `1.1.0` のように3つの整数で指定します。GUIのタイトルバーとEXEのファイルバージョン・製品バージョンに同じ値が使われます。著作権表示は[`build-config/Markdown-PDF.spec`](build-config/Markdown-PDF.spec)で設定します。

バージョン情報、標準の[`print.css`](src/assets/print.css)、[アプリアイコン](src/assets/Markdown-PDF.ico)はEXEに組み込まれます。変更した場合は再ビルドしてください。

## 配布用ZIPの作成

配布前に、EXEのビルドに使用したPythonと同梱ライブラリのバージョンが [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) の記載と一致するか確認してください。ZIPの作成時には自動照合しません。

EXEのビルド後に、プロジェクトのルートフォルダで次のコマンドを実行します。

```powershell
.\scripts\package.bat
```

[`scripts/package.bat`](scripts/package.bat) はビルド済みの `dist\MarkdownPDF.exe` から製品バージョンを読み取り、ZIPのファイル名（例：`dist\Markdown-PDF-v1.1.0-win64.zip`）と同梱の `Readme.txt` の先頭行に反映します。同名のZIPは作成に成功した時点で置き換えます。EXEの再ビルドは行いません。

ZIPにはEXE、配布用の [`Readme.txt`](Readme.txt)、`LICENSE`、[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) とそこから参照するライセンス原文、サンプルのMarkdownファイル2件と `変換例.pdf`、標準とGitHub風のCSSが入ります。

## ライセンス

Markdown-PDFは[MIT License](LICENSE)で公開されています。

Copyright (c) 2026 led-mirage

Windows EXEに含まれる第三者ソフトウェアについては、[Third-Party Notices](THIRD_PARTY_NOTICES.md)と[`licenses`](licenses/)を参照してください。

## バージョン履歴

### v1.1.0 (2026/12/30)

- 保存したPDFを既定のPDFビューアーで開く「PDF を開く」ボタンを追加

### v1.0.0 (2026/12/30)

- ファーストバージョン

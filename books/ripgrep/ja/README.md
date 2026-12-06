# はじめに

リポジトリの中から `TODO` を洗い出したい。`grep -rn TODO .` を実行すると、探していた行のほかに、`.git/hooks/` に置かれた見本ファイルの行まで出てくる。

```console
$ grep -rn TODO .
./web/app.js:11:// TODO: show the elapsed time of each task
./src/acme/server.py:28:    # TODO: shut down gracefully on SIGTERM
./src/acme/config.py:8:    # TODO: support the ACME_CONFIG environment variable
./bin/acme-deploy:7:# TODO: roll back on failure
./README.md:15:TODO: document the server mode.
./.git/hooks/sendemail-validate.sample:22:# Replace the TODO placeholders with appropriate checks according to your
./.git/hooks/sendemail-validate.sample:27:	# TODO: Replace with appropriate checks (e.g. spell checking).
./.git/hooks/sendemail-validate.sample:35:	# TODO: Replace with appropriate checks for this patch
./.git/hooks/sendemail-validate.sample:41:	# TODO: Replace with appropriate checks for the whole series
```

`node_modules/` やビルドの出力があれば、grep はそこも読みに行く。除外するには `--exclude-dir` を一つずつ足すことになり、探したい文字列よりオプションのほうが長くなっていく。

ripgrep（コマンド名は `rg`）は、ソースコードのような、Git で管理するファイルの検索に向けたコマンドである。カレントディレクトリ以下を再帰的にたどるのが初期設定で、`.gitignore` に載っているファイル、隠しファイル、バイナリファイルは自動で飛ばす。

```console
$ rg TODO
README.md
15:TODO: document the server mode.

src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM

bin/acme-deploy
7:# TODO: roll back on failure

web/app.js
11:// TODO: show the elapsed time of each task
```

![grep はすべてのファイルを開き、ripgrep は無視する規則に従って絞ってから開く](images/before-after.svg)

絞り込みは結果の雑音を減らすだけでなく、読むファイルの数も減らす。ディレクトリをたどる処理と検索を複数のスレッドで並列に進める作りとも合わさって、大きなリポジトリでも検索に待たされにくい。

## 対象読者

シェルでコマンドを実行でき、`grep` を使ったことがある人を想定している。正規表現を知っていると読みやすいが、第 2 部の[「正規表現の構文」](pattern/regex.md)で要点を説明する。Git の知識は `.gitignore` を扱う節で必要になる。

## 対象バージョン

本書の説明と実行例は ripgrep 16.0.0（2026 年 11 月 22 日リリース）にもとづく。手元のバージョンは `rg --version` で確かめられる。実行例は公式が配布する Linux x86_64 用のバイナリ（musl 版、PCRE2 入り）で採った。

```console
$ rg --version | head -1
ripgrep 16.0.0 (rev 669cb4c755)
```

## 表記

コマンドの入力行は `$` で始めて、出力と区別する。実行例のログイン名は `alice`、ホームディレクトリは `/home/alice` とした。

実行例は特に断らない限り `/home/alice/acme` の下で動かした。`acme` は、タスクを設定ファイルに書いて実行する小さなタスクランナー（Python 製）の Git リポジトリという想定である。この本のために作った架空のプロジェクトで、中身は次のとおりになる。

```text
acme/
├── .env                 Git の管理外（.gitignore に載っている）
├── .git/
├── .github/workflows/   CI の設定
├── .gitignore
├── Makefile
├── README.md
├── acme.toml            タスクの設定
├── assets/              logo.png、blob.dat（バイナリ）
├── bin/acme-deploy      拡張子のないシェルスクリプト
├── build/               ビルドの出力（.gitignore に載っている）
├── data/                CSV と、圧縮したアクセスログ
├── docs/                architecture.md、ja/guide.md、spec.pdf
├── legacy/              Shift_JIS、EUC-JP、UTF-16、CRLF のファイル
├── logs/app.log         ログ（.gitignore に載っている）
├── node_modules/        （.gitignore に載っている）
├── shared -> ../acme-shared   隣のディレクトリへのシンボリックリンク
├── src/acme/            Python のソース
├── tests/
├── vendor/lib.js        1 行が長い JavaScript
└── web/                 HTML、JavaScript、CSS
```

実行例は疑似端末の上で採った。ターミナルで実行したときと同じ形の出力を載せるためである。`rg` は出力先が端末かどうかで出力の形を変えるので、パイプやリダイレクトの先では見え方が違う（[「端末とパイプで出力の形が変わる」](basics/output-format.md)）。

`rg` は複数のファイルを並列に検索するため、複数のファイルにまたがる結果の並びは、実行のたびに変わることがある。本書に載せた結果はある一回の実行のものである。並びを固定する方法は[「`--sort` / `--sortr`: 並び順を決める」](output/sort.md)で説明する。

## 読み方

日々の操作は第 1 部の[「基本的な使い方」](basics/README.md)で足りる。第 2 部は探すパターン、探す対象の絞り込み、結果の見せ方、文字コードとバイナリ、検索の前に挟む変換の順に、必要なところから引ける。第 3 部は設定ファイル、速度、シェルとの連携を扱う。第 4 部にはほかのコマンドと組み合わせる実例を置いた。付録にはオプションと環境変数の一覧がある。

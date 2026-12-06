# 環境変数

`rg` が読む環境変数を、役割ごとにまとめる。

| 環境変数 | 内容 | 説明したページ |
|---|---|---|
| `RIPGREP_CONFIG_PATH` | 設定ファイルのパス。未設定や空なら、設定ファイルは読まれない | [「`RIPGREP_CONFIG_PATH`: 設定ファイルを読み込む」](../config/rc-file.md) |
| `RIPGREP_THREADS` | 検索に使うスレッドの数。`-j` がなければ使われる。`0` は自動 | [「`-j` / `RIPGREP_THREADS`: スレッド数を決める」](../performance/threads.md) |
| `NO_COLOR` | 設定されていると（値によらず）、`--color=auto` で色を付けない。リンクも付かない | [「`--color` / `--colors`: 色を決める」](../output/color.md) |
| `TERM` | 未設定か `dumb` のとき、`--color=auto` で色を付けない | [「`--color` / `--colors`: 色を決める」](../output/color.md) |
| `PATH` | `-z` の解凍のコマンドと、`--pre` のコマンドを探す場所 | [「`-z`: 圧縮ファイルを検索する」](../preprocess/search-zip.md) |
| `HOME`、`XDG_CONFIG_HOME` | グローバルな gitignore と、Git の設定ファイルの場所 | [「`.gitignore` / `.ignore` / `.rgignore`: 無視ファイルの優先順位」](../filter/ignore-files.md) |
| `GIT_CONFIG_GLOBAL`、`GIT_CONFIG_SYSTEM` | `core.excludesFile` を読む、Git の設定ファイルの場所 | [「`.gitignore` / `.ignore` / `.rgignore`: 無視ファイルの優先順位」](../filter/ignore-files.md) |
| `PWD` | カレントディレクトリを取得できないときの代わりに使われる | |
| `WSL_DISTRO_NAME` | `--hyperlink-format` の `{wslprefix}` に使われる | [「`--hyperlink-format`: パスをリンクにする」](../output/hyperlink.md) |

## ロケールの環境変数は読まない

`LANG` や `LC_ALL` のようなロケールの環境変数は、`rg` の動作に影響しない。`rg` は、常に UTF-8 と Unicode で検索する（[「Unicode と日本語の検索」](../pattern/unicode.md)）。

## 設定ファイルとの関係

`RIPGREP_THREADS` は、設定ファイルや、コマンドラインに `-j`（`--threads`）があれば、使われない。そのほかの環境変数は `rg` の起動時に、一度だけ読まれる。

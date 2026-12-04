# オプション一覧

`sed OPTION... [SCRIPT] [INPUT-FILE...]` で使えるオプションを、アルファベット順にまとめる。

| オプション | 内容 |
|---|---|
| `-b`、`--binary` | 入力を、バイナリーモードで開く。改行コードを区別する OS（Windows など）でだけ働く |
| `--debug` | スクリプトを整えた形で表示し、実行の様子を注釈する |
| `-E`、`-r`、`--regexp-extended` | 拡張正規表現を使う。移植するなら `-E` |
| `-e SCRIPT`、`--expression=SCRIPT` | スクリプトを追加する |
| `-f FILE`、`--file=FILE` | ファイルからスクリプトを読む |
| `--follow-symlinks` | `-i` のとき、シンボリックリンクの先を書き換える |
| `--help` | 使い方を表示して終了する |
| `-i[SUFFIX]`、`--in-place[=SUFFIX]` | ファイルを書き換える。接尾辞があればバックアップを残す |
| `-l N`、`--line-length=N` | `l` の折り返しの長さ。0 なら折り返さない |
| `-n`、`--quiet`、`--silent` | 自動出力を止める |
| `--posix` | GNU の拡張を無効にする |
| `--sandbox` | `e`、`r`、`w` を拒否する |
| `-s`、`--separate` | ファイルを別々に扱う |
| `-u`、`--unbuffered` | 入出力のバッファーを減らす |
| `--version` | バージョンを表示して終了する |
| `-z`、`--null-data`、`--zero-terminated` | 行の区切りを NUL にする |

詳しい説明は、次のページにある。

- `-n`: [「実行のしくみ: パターン空間とサイクル」](../cycle/README.md)
- `-e`、`-f`: [「スクリプトを書く」](../script/README.md)
- `-i`、`--follow-symlinks`: [「`-i`: ファイルを書き換える」](../basics/in-place.md)
- `-E`: [「正規表現」](../regex/README.md)
- `-s`: [「`-s`: ファイルごとに処理する」](../io/separate.md)
- `-z`: [「`-z`: NUL 区切りのデータを処理する」](../io/null-data.md)
- `-u`: [「`-u`: 出力を待たずに流す」](../io/unbuffered.md)
- `--posix`、`--sandbox`: [「`--posix` / `--sandbox`: 動作を制限する」](../io/modes.md)
- `--debug`: [「コマンドは上から順に実行される」](../cycle/order.md)
- `-l`: [「`=` / `l` / `F`: 行番号と見えない文字を調べる」](../commands/inspect.md)

スクリプトを渡す `-e` と `-f` を使わないときは、最初のオプション以外の引数がスクリプトになる。残りの引数が入力のファイルである。ファイル名の `-` は標準入力を指す。

## 環境変数

| 変数 | 内容 |
|---|---|
| `POSIXLY_CORRECT` | 設定すると、POSIX と食い違う GNU の挙動だけが、POSIX に合う |
| `COLS` | `l` の折り返しの長さの既定値。折り返しは `COLS` より 1 文字短くなる（`COLS=30` なら 29 文字） |
| `LC_ALL`、`LC_CTYPE`、`LANG` | 文字コードとメッセージの言語。UTF-8 のロケールなら、日本語の 1 文字を 1 文字として扱う |

## 終了ステータス

[「終了ステータス」](../io/exit-status.md)を参照する。

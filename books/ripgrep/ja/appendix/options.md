# オプション一覧

`rg -h` に載っているオプションを、種類ごとの表にまとめた。説明の列のリンクはそのオプションを説明したページである。値のあるオプションは `=` のあとに値の名前を書いた。一部のオプションには、反対の意味の `--no-` 付きのオプションがある。詳しい仕様は `rg --help` に書かれている。

本書の例に使ったバージョンは 16.0.0 である。

## 入力

| オプション | 内容 |
|---|---|
| `-e`、`--regexp=PATTERN` | [パターンを指定する（複数回指定できる）](../pattern/multiple.md) |
| `-f`、`--file=PATTERNFILE` | [パターンをファイルから読む](../pattern/multiple.md) |
| `--in=INPUTFILE` | [検索するパスの一覧を、改行区切りのファイルから読む](../filter/files.md) |
| `--in0=INPUTFILE` | [検索するパスの一覧を、NUL 区切りのファイルから読む](../filter/files.md) |
| `--pre=COMMAND` | [検索の前に、ファイルをコマンドで変換する](../preprocess/pre.md) |
| `--pre-glob=GLOB` | [`--pre` を適用するファイルを glob で限る](../preprocess/pre.md) |
| `-z`、`--search-zip` | [圧縮ファイルを解凍して検索する](../preprocess/search-zip.md) |

## 検索

| オプション | 内容 |
|---|---|
| `-s`、`--case-sensitive` | [大文字と小文字を区別する（初期設定）](../pattern/case.md) |
| `--crlf` | [CR LF を行の区切りとして扱う](../encoding/line-terminator.md) |
| `--dfa-size-limit=NUM` | [正規表現のキャッシュの上限](../performance/limits.md) |
| `-E`、`--encoding=ENCODING` | [ファイルの文字コードを指定する](../encoding/encoding.md) |
| `--engine=ENGINE` | [正規表現のエンジンを選ぶ（`default`、`pcre2`、`auto`）](../pattern/pcre2.md) |
| `-F`、`--fixed-strings` | [パターンを文字列として扱う](../pattern/fixed-strings.md) |
| `-i`、`--ignore-case` | [大文字と小文字を区別しない](../pattern/case.md) |
| `-v`、`--invert-match` | [一致しない行を選ぶ](../pattern/match-conditions.md) |
| `-x`、`--line-regexp` | [行全体に一致させる](../pattern/match-conditions.md) |
| `--max-bytes=NUM` | [1 ファイルから読むバイト数を限る](../output/limits.md) |
| `-m`、`--max-count=NUM` | [1 ファイルあたりの一致した行の数を限る](../output/limits.md) |
| `--mmap` | [可能なときはメモリマップで読む](../performance/limits.md) |
| `-U`、`--multiline` | [複数行にまたがる一致を許す](../pattern/multiline.md) |
| `--multiline-dotall` | [`.` が改行にも一致する](../pattern/multiline.md) |
| `--no-unicode` | [Unicode の解釈を止める（`\w` などが ASCII になる）](../pattern/unicode.md) |
| `--null-data` | [行の区切りを NUL にする](../encoding/line-terminator.md) |
| `-P`、`--pcre2` | [PCRE2 のエンジンを使う](../pattern/pcre2.md) |
| `--regex-size-limit=NUM` | [コンパイルした正規表現の大きさの上限](../performance/limits.md) |
| `-S`、`--smart-case` | [パターンが小文字だけなら区別しない](../pattern/case.md) |
| `--stop-on-nonmatch` | 一致した行のあとで、一致しない行に出会ったら、そのファイルの検索をやめる（この表のあとの節） |
| `-a`、`--text` | [バイナリの判定を止めて、テキストとして検索する](../encoding/binary.md) |
| `-j`、`--threads=NUM` | [スレッドの数を決める（0 で自動）](../performance/threads.md) |
| `-w`、`--word-regexp` | [単語として一致させる](../pattern/match-conditions.md) |
| `--auto-hybrid-regex` | [非推奨。`--engine auto` を使う](deprecated.md) |
| `--no-pcre2-unicode` | [非推奨。`--no-unicode` を使う](deprecated.md) |

## 絞り込み

| オプション | 内容 |
|---|---|
| `--binary` | [バイナリファイルもバイナリモードで検索する](../encoding/binary.md) |
| `-L`、`--follow` | [シンボリックリンクをたどる](../filter/walk.md) |
| `-g`、`--glob=GLOB` | [glob で含める、除外する（`!` で除外）](../filter/glob.md) |
| `--glob-case-insensitive` | [すべての glob の大文字と小文字を区別しない](../filter/glob.md) |
| `-G`、`--glob-not=GLOB` | [glob に一致するものを除く](../filter/glob.md) |
| `-.`、`--hidden` | [隠しファイルと隠しディレクトリを検索する](../filter/walk.md) |
| `--iglob=GLOB` | [大文字と小文字を区別しない glob](../filter/glob.md) |
| `--ignore-file=PATH` | [無視ファイルを追加で渡す](../filter/ignore-files.md) |
| `--ignore-file-case-insensitive` | [無視ファイルの規則の大文字と小文字を区別しない](../filter/ignore-files.md) |
| `-d`、`--max-depth=NUM` | [たどるディレクトリの深さを限る](../filter/walk.md) |
| `--max-filesize=NUM` | [指定より大きいファイルを検索しない](../filter/walk.md) |
| `--no-ignore` | [無視ファイルを使わない](../filter/ignore-files.md) |
| `--no-ignore-dot` | [`.ignore` と `.rgignore` を使わない](../filter/ignore-files.md) |
| `--no-ignore-exclude` | [`.git/info/exclude` を使わない](../filter/ignore-files.md) |
| `--no-ignore-files` | [`--ignore-file` で渡したファイルを使わない](../filter/ignore-files.md) |
| `--no-ignore-global` | [グローバルな gitignore を使わない](../filter/ignore-files.md) |
| `--no-ignore-parent` | [親ディレクトリの無視ファイルを使わない](../filter/ignore-files.md) |
| `--no-ignore-vcs` | [`.gitignore` などの、バージョン管理の無視ファイルを使わない](../filter/ignore-files.md) |
| `--no-require-git` | [Git のリポジトリの外でも `.gitignore` を使う](../filter/automatic.md) |
| `--one-file-system` | [別のファイルシステムのディレクトリに入らない](../filter/walk.md) |
| `-t`、`--type=TYPE` | [指定したタイプのファイルだけを検索する](../filter/type.md) |
| `-T`、`--type-not=TYPE` | [指定したタイプのファイルを除く](../filter/type.md) |
| `--type-add=TYPESPEC` | [ファイルタイプに glob を足す](../filter/type-define.md) |
| `--type-clear=TYPE` | [ファイルタイプの glob を空にする](../filter/type-define.md) |
| `-u`、`--unrestricted` | [絞り込みを、指定した回数だけ外す](../filter/unrestricted.md) |

## 出力

| オプション | 内容 |
|---|---|
| `-A`、`--after-context=NUM` | [一致した行の後ろの N 行も出力する](../output/context.md) |
| `-B`、`--before-context=NUM` | [一致した行の前の N 行も出力する](../output/context.md) |
| `--block-buffered` | 出力をブロック単位でバッファーする（この表のあとの節） |
| `-b`、`--byte-offset` | [行の先頭のバイトの位置を付ける](../output/layout.md) |
| `--color=WHEN` | [色を付けるかどうかを決める](../output/color.md) |
| `--colors=COLOR_SPEC` | [色と装飾を指定する](../output/color.md) |
| `--column` | [一致した桁の位置を付ける](../output/layout.md) |
| `-C`、`--context=NUM` | [一致した行の前後の N 行も出力する](../output/context.md) |
| `--context-separator=SEP` | [一致のまとまりの区切りを決める](../output/context.md) |
| `--field-context-separator=SEP` | [前後の行の、フィールドの区切りを決める](../output/context.md) |
| `--field-match-separator=SEP` | [一致した行の、フィールドの区切りを決める](../output/context.md) |
| `--heading` | [結果をファイルごとにまとめる](../basics/output-format.md) |
| `-h`、`--help` | [ヘルプを表示する（`-h` は短い形式、`--help` は長い形式）](../shell/completion.md) |
| `--hostname-bin=COMMAND` | [ホスト名を出力するコマンドを指定する](../output/hyperlink.md) |
| `--hyperlink-format=FORMAT` | [パスをリンクにする書式を指定する](../output/hyperlink.md) |
| `--include-zero` | [`-c` で、一致が 0 のファイルも出力する](../output/summary.md) |
| `--line-buffered` | 出力を行ごとにバッファーする（この表のあとの節） |
| `-n`、`--line-number` | [行番号を付ける](../basics/output-format.md) |
| `-N`、`--no-line-number` | [行番号を付けない](../basics/output-format.md) |
| `-M`、`--max-columns=NUM` | [指定より長い行を出力しない](../output/limits.md) |
| `--max-columns-preview` | [長い行の、先頭の部分を表示する](../output/limits.md) |
| `-0`、`--null` | [パスのあとに NUL を出力する](../output/layout.md) |
| `-o`、`--only-matching` | [一致した部分だけを出力する](../output/replace.md) |
| `--path-separator=SEP` | [出力するパスの区切り文字を変える](../output/layout.md) |
| `--passthru` | [一致しない行も出力する](../output/replace.md) |
| `-p`、`--pretty` | [色、見出し、行番号をまとめて有効にする](../output/layout.md) |
| `-q`、`--quiet` | [何も出力しない（終了コードで知らせる）](../basics/exit-status.md) |
| `-r`、`--replace=TEXT` | [一致した部分を置き換えて出力する](../output/replace.md) |
| `--sort=SORTBY` | [結果を昇順に並べる](../output/sort.md) |
| `--sortr=SORTBY` | [結果を降順に並べる](../output/sort.md) |
| `--trim` | [行頭の空白を省く](../output/limits.md) |
| `--vimgrep` | [`パス:行:桁:本文` の形で、一致ごとに出力する](../output/layout.md) |
| `-H`、`--with-filename` | [ファイル名を付ける](../basics/output-format.md) |
| `-I`、`--no-filename` | [ファイル名を付けない](../basics/output-format.md) |
| `--sort-files` | [非推奨。`--sort path` を使う](deprecated.md) |

## 出力の形式

| オプション | 内容 |
|---|---|
| `-c`、`--count` | [ファイルごとの、一致した行の数を出す](../output/summary.md) |
| `--count-matches` | [ファイルごとの、一致した部分の数を出す](../output/summary.md) |
| `-l`、`--files-with-matches` | [一致のあるファイルのパスを出す](../output/summary.md) |
| `--files-without-match` | [一致のないファイルのパスを出す](../output/summary.md) |
| `--json` | [結果を JSON Lines で出す](../output/json.md) |

## ログ

| オプション | 内容 |
|---|---|
| `--debug` | [デバッグの出力を出す](../filter/debug.md) |
| `--no-ignore-messages` | 無視ファイルの構文エラーのメッセージを出さない（この表のあとの節） |
| `--no-messages` | [一部のエラーのメッセージを出さない](../basics/exit-status.md) |
| `--stats` | [検索の統計を出す](../output/limits.md) |
| `--trace` | [さらに詳しい動作の出力を出す](../filter/debug.md) |

## そのほか

| オプション | 内容 |
|---|---|
| `--files` | [検索の対象になるファイルを一覧する](../filter/files.md) |
| `--generate=KIND` | [man ページと補完スクリプトを生成する](../shell/completion.md) |
| `--no-config` | [設定ファイルを読まない](../config/precedence.md) |
| `--pcre2-version` | [PCRE2 のバージョンを出す](../pattern/pcre2.md) |
| `--type-list` | [ファイルタイプの一覧を出す](../filter/type.md) |
| `-V`、`--version` | [`rg` のバージョンと、組み込まれた機能を出す](../intro/install.md) |

## 表のオプションのうち、専用のページがないもの

### `--stop-on-nonmatch`

一致した行を見つけたあとで、一致しない行に出会うと、そのファイルの検索をやめる。一致する行が連続して並んでいるはずのとき（行が整列されているファイルなど）に、残りを読まずに済む。`-U` を打ち消す。

```console
$ printf 'a1\na2\nb\na3\n' | rg a
a1
a2
a3
$ printf 'a1\na2\nb\na3\n' | rg --stop-on-nonmatch a
a1
a2
```

### `--line-buffered` / `--block-buffered`

`rg` は、出力が端末のときは行ごとに、パイプやファイルのときはまとまった大きさごとに、出力を書き出す。`--line-buffered` は、行ごとの書き出しを強制する。`tail -f` の出力を `rg` に通し、さらに次のコマンドに渡すような、続けて流れてくる出力を扱うときに使う。`--block-buffered` は、まとまった大きさごとの書き出しを強制する。端末に大量の出力をするときに向く。

### `--no-ignore-messages`

無視ファイルの構文に誤りがあるとき、`rg` は標準エラー出力にメッセージを出す。このオプションはその種類のメッセージだけを出さない。

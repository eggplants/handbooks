# `--heading` / `--column` / `--vimgrep` / `-p`: 表示の形を変える

一致した行の前に付く情報（ファイル名、行番号、桁）と、行のまとめ方はオプションで変えられる。`--heading` と `-n` は[「端末とパイプで出力の形が変わる」](../basics/output-format.md)で説明した。

## `--column`: 桁の位置を出力する

`--column` は、一致した部分が始まる桁を、行番号のあとに付ける。桁は 1 から数える。

```console
$ rg --column port acme.toml
3:1:port = 8080
```

**桁は文字の数ではなくバイトの数で数える。** UTF-8 の日本語の文字は 1 文字が 3 バイトなので、日本語を含む行では見た目の位置より大きな値になる。

```console
$ rg --column タスク docs/ja/guide.md
3:18:acme は小さなタスクランナーである。設定ファイル `acme.toml` にタスクを書き、`acme run` で実行する。
5:4:## タスク
7:1:タスクのタイムアウトは 30 秒が既定である。
```

3 行目の `タスク` は行の先頭から数えて 10 文字目にあるが、桁は 18 と出力された。

## `--vimgrep`: エディターが読む形で出力する

`--vimgrep` は、`パス:行:桁:本文` の形で、一致した部分ごとに 1 行を出力する。同じ行に複数の一致があれば、一致の数だけ行が出る。Vim の quickfix のような、この形を読めるエディターに渡すためのオプションである。

```console
$ rg --vimgrep time src/acme/utils.py
src/acme/utils.py:1:8:import time
src/acme/utils.py:18:13:            time.sleep(delay)
```

`--vimgrep` は、`--heading` を打ち消し、`-n` と `--column` を有効にする。

## `-b`: バイトの位置を出力する

`-b`（`--byte-offset`）は、行の先頭がファイルの先頭から何バイトの位置にあるか（0 から数える）を付ける。

```console
$ rg -b def src/acme/utils.py
4:14:def format_duration(seconds):
11:186:def retry(func, attempts=3, delay=1.0):
```

## `-p`: 見やすい形にまとめて指定する

`-p`（`--pretty`）は、`--color=always`、`--heading`、`-n` をまとめたものである。出力を、色を表示できるページャーに渡すときに使う。

```console
$ rg -p TODO | less -R
```

## `-0`: パスの終わりに NUL を付ける

`-0`（`--null`）は、パスのあとに、区切りの記号の代わりに NUL バイトを出力する。ファイル名に空白や改行が含まれていても、`xargs -0` が正しく読める。

```console
$ rg -l -0 TODO | xargs -0 echo
README.md bin/acme-deploy web/app.js src/acme/config.py src/acme/server.py
```

## `--path-separator`: パスの区切りを変える

`--path-separator` は、出力するパスの区切り文字を変える。パスの区切りが `\` になる Windows で、`/` を使うシェル（Git Bash など）と合わせるときに使う。

```console
$ rg --path-separator '|' -l TODO
README.md
bin|acme-deploy
web|app.js
src|acme|config.py
src|acme|server.py
```

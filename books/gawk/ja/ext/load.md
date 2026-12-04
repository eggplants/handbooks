# `@load`: 拡張ライブラリを使う

ファイルの情報を取りたい、ディレクトリの中身を読みたい、スリープしたい。awk の言語だけでは書けないこうした処理を、gawk は C で書いた拡張を実行時に読み込んで使えるようにしている。

## 同梱されている拡張

標準でビルドすると、次の拡張が入る。

| 拡張 | 追加される関数 |
|---|---|
| `filefuncs` | `stat()`、`chdir()`、`fts()` など、ファイルの情報とディレクトリ |
| `readfile` | `readfile()`: ファイル全体を文字列で読む |
| `readdir` | ディレクトリの中身を、`getline` で読めるようにする |
| `ordchr` | `ord()`、`chr()`: 文字と文字コードの変換 |
| `time` | `gettimeofday()`、`sleep()` |
| `fnmatch` | `fnmatch()`: ファイル名のパターンの照合 |
| `rwarray` | `writea()`、`reada()`: 配列を保存して復元する |
| `intdiv` | `intdiv()`: 整数の割り算の商と余り |
| `inplace` | `-i inplace` の実体 |
| `fork` | `fork()`、`wait()` など |
| `revoutput`、`revtwoway` | 出力の処理を差し替える拡張を作るためのサンプル |

## `@load` で読み込む

プログラムの冒頭に `@load "名前"` を書くか、コマンドラインで `-l 名前`（`--load`）を付ける。拡張は環境変数 `AWKLIBPATH` に並んだディレクトリから探される。

```console
$ gawk '@load "filefuncs"
BEGIN { r = stat("staff.txt", info); print r, info["size"], info["type"] }'
0 64 file
$ gawk '@load "readfile"
BEGIN { s = readfile("dup.txt"); print length(s) }'
39
$ gawk -l ordchr 'BEGIN { print ord("A"), chr(97), ord("あ") }'
65 a 12354
```

`stat()` は、ファイルの情報を配列に入れて、成功すれば 0 を返す。`ord("あ")` は、文字コードの 12354 を返す。

## 配列を保存して、あとで復元する

`rwarray` の `writea()` で、配列をバイナリファイルに保存して、`reada()` で読み戻せる。

```console
$ gawk '@load "rwarray"
BEGIN { a["x"] = 1; a["y"] = 2; writea("dump.bin", a); delete a; reada("dump.bin", a); print length(a), a["y"] }'
2 2
```

## 整数の割り算

`intdiv()` は、商と余りを、整数のまま配列に入れて返す。

```console
$ gawk '@load "intdiv"
BEGIN { intdiv(17, 5, r); print r["quotient"], r["remainder"] }'
3 2
```

## 読み込みに失敗したとき

見つからない拡張を読み込もうとすると、エラーで止まる。

```console
$ gawk '@load "nonexist"
BEGIN { }'
gawk: cmd. line:1: error: cannot open shared library `nonexist' for reading: No such file or directory
```

`--sandbox` のもとでは、`@load` は使えない。自分で拡張を書くための API は gawk のマニュアルの「Writing Extensions for gawk」の章で説明されている。

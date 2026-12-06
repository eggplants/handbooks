# `-z`: 圧縮ファイルを検索する

アクセスログを、圧縮したまま検索したい。`rg` は、圧縮ファイルをバイナリとして外すので、何も見つからない。

```console
$ rg favicon data; echo "exit=$?"
exit=1
```

`-z`（`--search-zip`）を付けると、`rg` は、ファイルの形式に合う解凍のコマンドを実行して、解凍された中身を検索する。

```console
$ rg -z favicon data
data/access.txt.bz2
2:127.0.0.1 - - [07/Dec/2026:10:00:05 +0900] "GET /favicon.ico HTTP/1.1" 404 9

data/access.txt.gz
2:127.0.0.1 - - [07/Dec/2026:10:00:05 +0900] "GET /favicon.ico HTTP/1.1" 404 9

data/access.txt.xz
2:127.0.0.1 - - [07/Dec/2026:10:00:05 +0900] "GET /favicon.ico HTTP/1.1" 404 9

data/access.txt.zst
2:127.0.0.1 - - [07/Dec/2026:10:00:05 +0900] "GET /favicon.ico HTTP/1.1" 404 9
```

## 対応する形式

| 形式 | ファイル名 | 解凍に使うコマンド |
|---|---|---|
| gzip | `.gz`、`.tgz` | `gzip` |
| bzip2 | `.bz2`、`.tbz2` | `bzip2` |
| xz | `.xz`、`.txz` | `xz` |
| lzma | `.lzma` | `xz` |
| lz4 | `.lz4` | `lz4` |
| Brotli | `.br` | `brotli` |
| Zstandard | `.zst`、`.zstd` | `zstd` |
| compress | `.Z` | `uncompress` |

`rg` は解凍の処理を持たないので、これらのコマンドが `PATH` にあることが前提である。

**解凍のコマンドが `PATH` にない形式は、エラーにならず、解凍されないまま扱われる。** そのため、圧縮ファイルがバイナリとして外れ、何も見つからない。`gzip` だけがある環境を作って確かめる。

```console
$ PATH=$HOME/min rg -z -l api data
data/access.txt.gz
```

`.gz` のファイルは見つかったが、`.bz2`、`.xz`、`.zst` のファイルは一覧に出ていない。

## 拡張子が違っても形式を見分ける

ファイル名の拡張子が圧縮の形式を表していなくても、`rg` はファイルの先頭の数バイト（マジックナンバー）で形式を見分ける。lzma と Brotli のように、マジックナンバーのない形式だけは、拡張子で見分ける。

```console
$ cp data/access.txt.gz data/blob.bin
$ rg -z -c favicon data/blob.bin
1
```

## アーカイブは検索しない

`-z` は、1 つのファイルを圧縮した形式だけが対象である。`.tar.gz` のような、複数のファイルをまとめたアーカイブは、解凍すると `tar` の形式になる。`tar` は NUL バイトを含むので、バイナリとして扱われ、中のファイルは検索されない。

```console
$ tar czf data/a.tar.gz src
$ rg -z 'def retry' data/a.tar.gz
binary file matches (found "\0" byte around offset 4)
```

## 性能

解凍はファイルごとにコマンドを起動して行う。圧縮ファイルが多いと、起動した回数だけ時間がかかる。ふだんの検索には付けず、圧縮ファイルを検索するときだけ付けるとよい。

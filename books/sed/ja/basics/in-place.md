# `-i`: ファイルを書き換える

設定ファイルを、コマンド一行で書き換えたい。`-i` オプションを付けると、sed は結果を標準出力ではなく、入力のファイルに書き戻す。

```console
$ cp server.conf work.conf
$ sed -i 's/8080/9090/' work.conf
$ cat work.conf
# server settings
port=9090
host=localhost
debug=false
log_level=info
```

`-i` は書き換えたあとの出力を何も表示しない。元に戻せないので、バックアップを残すか、先に結果を確かめておくとよい。

## バックアップを残す

`-i` の直後に接尾辞を書くと、元のファイルがその名前で残る。

```console
$ cp server.conf work.conf
$ sed -i.bak 's/8080/9090/' work.conf
$ ls work.conf*
work.conf  work.conf.bak
$ diff work.conf.bak work.conf
2c2
< port=8080
---
> port=9090
```

接尾辞にアスタリスク `*` が含まれていれば、`*` は元のファイル名に置き換わる。`-i'bak_*'` なら `bak_work.conf` になる。バックアップを別のディレクトリに置くこともできる（ディレクトリは先に作っておく）。

```console
$ mkdir backup
$ sed -i'backup/*' 's/9090/7070/' work.conf
$ ls backup
work.conf
```

## `-i` の直後にほかのオプションを書かない

`-i` の接尾辞は、オプションの直後に続く文字がすべて接尾辞になる。そのため、`-i` のあとに短いオプションを続けて書くと、意図しないバックアップができる。

```console
$ cp server.conf work2.conf
$ sed -iE 's/8080/9090/' work2.conf
$ ls work2.conf*
work2.conf  work2.confE
```

`-iE` は `-E -i` ではなく、接尾辞 `E` を付けた `-i` として読まれ、`work2.confE` というバックアップができた。`-E` と一緒に使うなら、`-Ei` と書く。

**`-n` と `-i` を一緒に使うと、ファイルが空になる。** `-n` は自動の出力を止めるので、`p` を書かなければ、書き戻す内容が何もなくなる。

```console
$ cp fruits.txt f.txt
$ sed -ni 's/apple/X/' f.txt
$ wc -c f.txt
0 f.txt
```

置換した行を残したいなら、`p` を書くか、`-n` を使わない。

## 複数のファイルをまとめて書き換える

ファイル名を並べると、それぞれのファイルを別々に処理する。`-i` は自動で `-s`（ファイルを別々のものとして扱う）も有効にする。

```console
$ cp hello.txt h1.txt
$ cp hello.txt h2.txt
$ sed -i 's/hello/Hi/' h1.txt h2.txt
$ cat h1.txt h2.txt
Hi world
Hi sed
goodbye world
Hi world
Hi sed
goodbye world
```

## シンボリックリンクは壊れる

`-i` は一時ファイルに書いてから名前を付け替える。入力がシンボリックリンクだと、リンクが通常のファイルに置き換わる。

```console
$ ln -s hello.txt link.txt
$ sed -i 's/hello/HELLO/' link.txt
$ ls -l link.txt | cut -c1-10
-rw-rw-r--
$ head -1 hello.txt
hello world
```

`link.txt` は通常のファイル（先頭が `-`）になり、リンク先の `hello.txt` は変わらなかった。リンク先のファイルを書き換えたいときは、`--follow-symlinks` を付ける。

```console
$ rm link.txt
$ ln -s hello.txt link.txt
$ sed -i --follow-symlinks 's/hello/HELLO/' link.txt
$ ls -l link.txt | cut -c1-10
lrwxrwxrwx
$ head -1 hello.txt
HELLO world
```

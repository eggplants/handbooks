# `fold` / `fmt` / `split` / `csplit`: 折り返す、分ける

```console
$ fold -w 20 long.txt
The quick brown fox 
jumps over the lazy 
dog.
$ fold -s -w 20 long.txt
The quick brown fox 
jumps over the lazy 
dog.
$ fmt -w 25 long.txt
The quick brown fox jumps
over the lazy dog.
$ printf 'a\tb\n' | expand -t 4 | cat -A
a   b$
$ printf 'a    b\n' | unexpand -a | cat -A
a    b$
```

`fold -w N` はN 桁で行を折り返す。単語の途中で切れるのを避けるには、`-s` で空白の位置で切る。`fmt` は段落を整えて折り返す。段落の区切り（空行）を保ち、長さの目標を `-w` で与える。`expand` はタブを空白に、`unexpand` は空白をタブに直す。

## `split`: ファイルを分割する

```console
$ split -l 5 access.log part-
$ ls part-*
part-aa
part-ab
part-ac
$ wc -l part-*
  5 part-aa
  5 part-ab
  2 part-ac
 12 total
$ split -b 200 -d access.log chunk
$ ls chunk*
chunk00
chunk01
chunk02
chunk03
chunk04
$ cat part-* | cmp - access.log && echo same
same
```

`split -l N` は N 行ごと、`-b N` は N バイトごとに分ける。出力ファイル名は接頭辞（既定は `x`）に、`aa`、`ab`、…と続く。`-d` で数字にする。`-n N` はN 個に等分する。`cat` でつなぎ直せば元に戻る。

## `csplit`: 内容で分割する

```console
$ csplit -z -f sec- ini.txt '/^\[/' '{*}'
6
8
6
$ head sec-*
==> sec-00 <==
[a]
x

==> sec-01 <==
[b]
y
z

==> sec-02 <==
[c]
w
```

`csplit` は行番号や正規表現で分ける位置を指定する。`'{*}'` はできるだけ繰り返す。`-z` は空のファイルを作らない。標準出力には、各ファイルのバイト数が出る。

## uutils では

ここに挙げた例は uutils でも GNU と同じ出力になる。

```console
$ split -l 5 access.log part2-
$ ls part2-*
part2-aa
part2-ab
part2-ac
$ csplit -z -f sec2- ini.txt '/^\[/' '{*}'
6
8
6
$ fold -s -w 20 long.txt
The quick brown fox 
jumps over the lazy 
dog.
$ fmt -w 25 long.txt
The quick brown fox jumps
over the lazy dog.
```

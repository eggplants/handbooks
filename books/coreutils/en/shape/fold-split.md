# `fold` / `fmt` / `split` / `csplit`: wrap and split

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

`fold -w N` wraps lines at N columns. To avoid breaking in the middle of a word, add `-s`, which breaks at spaces. `fmt` reflows paragraphs. It keeps paragraph breaks (blank lines), and `-w` gives the target width. `expand` converts tabs to spaces, and `unexpand` converts spaces to tabs.

## `split`: divide a file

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

`split -l N` divides a file every N lines, and `-b N` every N bytes. Output file names are the prefix (`x` by default) followed by `aa`, `ab`, and so on. `-d` uses numbers instead. `-n N` divides the file into N equal parts. Joining the pieces again with `cat` restores the original.

## `csplit`: divide by content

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

`csplit` takes line numbers or regular expressions as the places to divide. `'{*}'` repeats as many times as possible. `-z` does not create empty files. The standard output shows the byte count of each file.

## In uutils

The examples listed here produce the same output in uutils as in GNU.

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

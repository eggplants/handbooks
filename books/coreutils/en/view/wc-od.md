# `wc` / `od`: count and inspect bytes

```console
$ wc access.log
 12 120 957 access.log
$ wc -l -w -c access.log
 12 120 957 access.log
$ wc -L access.log
82 access.log
$ wc mix.txt
 2  3 28 mix.txt
$ wc -m mix.txt
18 mix.txt
```

`wc` prints the line, word, and byte counts, in that order. `-l` prints lines, `-w` words, `-c` bytes, `-m` characters, and `-L` the display width of the longest line. Japanese text has different byte and character counts (`こんにちは` is 15 bytes and 5 characters).

With several files, a total line is added at the end.

```console
$ wc -l access.log mix.txt
 12 access.log
  2 mix.txt
 14 total
$ cat access.log mix.txt | wc -l
14
$ wc -l < access.log
12
$ wc --files0-from=<(printf 'access.log\0mix.txt\0') -l
12 access.log
2 mix.txt
14 total
```

To avoid printing the file name, read from standard input, as in `wc -l < file`. `--files0-from` reads NUL-separated file names, such as the output of `find -print0`.

## `od`: inspect bytes

`od` lays out the contents of a file in forms such as octal, hexadecimal, and characters.

```console
$ printf 'Hello\n\tworld\n' | od -c
0000000   H   e   l   l   o  \n  \t   w   o   r   l   d  \n
0000015
$ printf 'Hello\n' | od -An -tx1
 48 65 6c 6c 6f 0a
$ printf 'こんにちは\n' | od -An -tx1
 e3 81 93 e3 82 93 e3 81 ab e3 81 a1 e3 81 af 0a
$ printf 'AB' | od -An -tu1
  65  66
```

`-c` shows characters, and `-t x1` shows each byte in hexadecimal. `-A n` removes the offset shown at the left edge. `-t u1` shows unsigned decimal integers.

`od` is a command defined by POSIX, so you can use it without installing an extra package such as `xxd`.

## In uutils

The examples listed here produce the same output in uutils as in GNU.

```console
$ wc -l -w -c access.log
 12 120 957 access.log
$ wc -L access.log
82 access.log
$ wc -m mix.txt
18 mix.txt
$ printf 'Hello\n\tworld\n' | od -c
0000000   H   e   l   l   o  \n  \t   w   o   r   l   d  \n
0000015
$ printf 'こんにちは\n' | od -An -tx1
 e3 81 93 e3 82 93 e3 81 ab e3 81 a1 e3 81 af 0a
```

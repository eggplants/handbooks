# `cut` / `paste` / `tr`: work with columns and characters

```console
$ cut -d, -f1,3 p.csv
alice,tokyo
bob,osaka
$ cut -d, -f2- p.csv
30,tokyo
25,osaka
$ cut -c1-5 p.csv
alice
bob,2
$ cut -d' ' -f1,9 access.log | head -n 3
192.0.2.10 200
192.0.2.11 200
192.0.2.10 200
$ cut -d, -f1,3 --output-delimiter=' / ' p.csv
alice / tokyo
bob / osaka
```

`cut` extracts fields separated by the delimiter (`-d`) with `-f`, character positions with `-c`, and byte positions with `-b`. `3-` means field 3 onward, `-3` means up to field 3, and `1,3` means fields 1 and 3. The delimiter is limited to a single character, so the command is not suited to splitting fields that are separated by runs of spaces.

**`cut` does not reorder fields into the order you specify.** Even if you write `-f3,1`, the output has field 1 first and field 3 second.

```console
$ cut -d, -f3,1 p.csv
alice,tokyo
bob,osaka
$ awk -F, '{print $3, $1}' p.csv
tokyo alice
osaka bob
```

To change the order, use `awk`.

## `paste`: glue files together as columns

```console
$ paste l1 l2
a	1
b	2
c	3
$ paste -d, l1 l2
a,1
b,2
c,3
$ paste -s l1
a	b	c
$ paste -sd, l1
a,b,c
```

`paste` joins the lines with the same line number from several files with tabs and prints them. `-s` puts all the lines of one file on a single line. `-d` sets the delimiter character. `paste -sd, file` is the standard idiom for joining lines with a delimiter.

## `tr`: replace, delete, and squeeze characters

```console
$ echo 'Hello World' | tr a-z A-Z
HELLO WORLD
$ echo 'Hello World' | tr -d 'lo'
He Wrd
$ echo 'a   b    c' | tr -s ' '
a b c
$ echo 'hello' | tr -c 'a-z' '_'
hello_
$ printf 'a,b,c\n' | tr ',' '\n'
a
b
c
$ echo 'Hello' | tr '[:lower:]' '[:upper:]'
HELLO
```

`tr` reads only standard input and cannot take a file name as an argument. `tr SET1 SET2` replaces each character in SET1 with the character at the same position in SET2. `-d` deletes, `-s` squeezes runs into one, and `-c` operates on the complement of the set. Character classes such as `[:lower:]` and `[:digit:]` are also available.

**`tr` does not treat a multibyte character as one character.** In text that contains Japanese, replacement happens byte by byte, and characters can be corrupted.

```console
$ echo 'こんにちは' | tr 'こ' 'x'
xxxx�xxx�xx�xx�
```

## In uutils

`cut` does not reorder fields, and `tr` corrupts Japanese text. These two behaviors are the same as in GNU.

```console
$ cut -d, -f3,1 p.csv
alice,tokyo
bob,osaka
$ paste -sd, l1
a,b,c
$ tr -s ' ' < <(echo 'a   b    c')
a b c
$ echo 'こんにちは' | tr 'こ' 'x'
xxxx�xxx�xx�xx�
```

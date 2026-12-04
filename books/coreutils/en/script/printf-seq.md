# `printf` / `echo` / `seq` / `shuf`: generate output

```console
$ printf '%s\n' hello world
hello
world
$ printf '%5d|%-5d|%05d\n' 42 42 42
   42|42   |00042
$ printf '%.2f\n' 3.14159
3.14
$ printf '%x %o %c\n' 255 8 A
ff 10 A
$ printf '%s=%s\n' a 1 b 2
a=1
b=2
$ printf 'no newline'; echo
no newline
$ printf '%b\n' 'a\tb'
a	b
$ printf '%s\n' 'a b' 'c d' | wc -l
2
```

`printf` prints according to a format (`%s` for a string, `%d` for an integer, `%f` for a decimal number, `%x` for hexadecimal). If there are more arguments than the format uses, the format is reused. Unlike `echo`, it does not add a trailing newline automatically.

**`echo -n` and `echo -e` behave differently depending on the implementation.** To keep a script portable, use `printf`. The `echo` in coreutils accepts `-n`, `-e`, and `-E`.

```console
$ echo -n 'no newline'; echo
no newline
$ echo -e 'a\tb'
a	b
$ echo 'a\tb'
a\tb
$ echo -- -n
-- -n
```

## `seq`: number sequences

```console
$ seq 3
1
2
3
$ seq 2 4
2
3
4
$ seq 1 2 9
1
3
5
7
9
$ seq 5 -1 1 | tr '\n' ' '; echo
5 4 3 2 1 
$ seq -s, 1 5
1,2,3,4,5
$ seq -w 8 11
08
09
10
11
$ seq -f 'file%02g.txt' 1 3
file01.txt
file02.txt
file03.txt
$ seq 0 0.5 2
0.0
0.5
1.0
1.5
2.0
```

There are three forms: `seq LAST`, `seq FIRST LAST`, and `seq FIRST INCREMENT LAST`. `-s` sets the separator, `-w` pads with zeros to equal width, and `-f` takes a `printf`-style format. It also handles decimals. Unlike the shell's `{1..10}`, `for i in $(seq 1 10)` lets you write a range that uses a variable (`seq 1 "$n"`).

## `shuf`: shuffle

```console
$ seq 5 | shuf --random-source=<(yes) | tr '\n' ' '; echo
2 1 3 4 5 
$ seq 10 | shuf -n 3 | wc -l
3
$ shuf -e red green blue --random-source=<(yes) | tr '\n' ' '; echo
green red blue 
$ shuf -i 1-100 -n 1 | grep -cE '^[0-9]+$'
1
```

`shuf` shuffles lines into random order. `-n N` outputs only N lines, `-e` treats its arguments as lines, `-i LO-HI` uses the integers in a range, and `-r` samples with repetition allowed. The result changes on every run, so these examples fix the source of randomness with `--random-source` to make them reproducible.

## `yes` / `tee` / `basename` / `dirname` / `readlink`: repeat, split output, handle paths

```console
$ yes | head -n 3
y
y
y
$ yes 'y/n?' | head -n 2
y/n?
y/n?
$ echo hello | tee out.txt | tr a-z A-Z; cat out.txt
HELLO
hello
$ echo more | tee -a out.txt >/dev/null; cat out.txt
hello
more
$ basename /home/alice/work/file.tar.gz
file.tar.gz
$ basename /home/alice/work/file.tar.gz .gz
file.tar
$ dirname /home/alice/work/file.tar.gz
/home/alice/work
$ realpath ../work/./out.txt
/home/alice/work/out.txt
$ realpath -m /no/such/path
/no/such/path
$ readlink -f ../work/out.txt
/home/alice/work/out.txt
```

`yes` prints the given string endlessly and automates confirmation answers. `tee` writes standard input to both a file and standard output; `-a` appends. `basename` extracts the last component of a path, and `dirname` extracts the rest. `realpath` and `readlink -f` resolve symbolic links, `.`, and `..` to produce an absolute path. `realpath -m` also accepts paths that do not exist.

## In uutils

The examples listed here produce the same output in uutils as in GNU.

```console
$ printf '%5d|%-5d|%05d\n' 42 42 42
   42|42   |00042
$ printf '%b\n' 'a\tb'
a	b
$ seq -f 'file%02g.txt' 1 3
file01.txt
file02.txt
file03.txt
$ seq 0 0.5 2
0.0
0.5
1.0
1.5
2.0
$ echo -e 'a\tb'
a	b
$ basename /home/alice/work/file.tar.gz .gz
file.tar
$ realpath -m /no/such/path
/no/such/path
```

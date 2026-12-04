# `r` / `R` / `w` / `W`: read and write files

## `r`: insert the contents of a file after a line

`r file` outputs the whole contents of the file after the specified line.

```console
$ cat hello.txt
hello world
hello sed
goodbye world
$ seq 3 | sed '2r hello.txt'
1
2
hello world
hello sed
goodbye world
3
```

If the file does not exist, nothing is output, and it is not an error.

```console
$ seq 3 | sed '$r nofile'
1
2
3
```

If you specify line number 0, you can insert the contents of the file before the first line.

```console
$ seq 3 | sed '0r hello.txt'
hello world
hello sed
goodbye world
1
2
3
```

## `R`: read one line at a time from a file

Each time it runs, `R file` reads the next line from the file and outputs it. When the file runs out of lines, nothing is output after that.

```console
$ seq 3 | sed 'R hello.txt'
1
hello world
2
hello sed
3
goodbye world
```

You can use it to interleave the lines of two files.

## `w`: write the pattern space to a file

`w file` writes the pattern space to the file. The file is recreated empty when sed starts running (even if no line is written, an empty file remains).

```console
$ sed -n '/an/w out.txt' fruits.txt
$ cat out.txt
banana
```

If you give `/dev/stdout` as the file name, the line is written to standard output, and `/dev/stderr` writes to standard error. Together with `-i`, use this to write the lines you want on the screen, not into the file being rewritten.

```console
$ seq 3 | sed -n 'w /dev/stdout'
1
2
3
```

## `W`: write only the first line to a file

`W` writes the pattern space up to the first newline. Use it when the pattern space holds several lines.

## Reading and writing files can be disabled with `--sandbox`

`r`, `R`, `w`, and `W`, along with `e`, `s///e`, and `s///w`, read and write files or run commands. When you run a script built from untrusted input, add `--sandbox`. A script that contains any of these causes an error before it runs.

```console
$ sed --sandbox 'w out' hello.txt
sed: -e expression #1, char 1: e/r/w commands disabled in sandbox mode
```

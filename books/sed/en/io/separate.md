# `-s`: process each file separately

When you pass several files, sed reads them as one long input. With `-s` (`--separate`), it treats the files as separate.

![Without -s, the two files are joined into one; with -s, line numbers restart for each file.](../images/separate.svg)

There are four differences.

- Line numbers restart from 1 for each file.
- `$` refers to the last line of each file.
- A range (`/start/,/end/`) does not cross the boundary between files.
- The file read by `R` goes back to its beginning every time the input file changes.

```console
$ sed -n '1p' fruits.txt hello.txt
apple
$ sed -s -n '1p' fruits.txt hello.txt
apple
hello world
$ sed -s -n '$p' fruits.txt hello.txt
grape
goodbye world
```

`-i` includes `-s`, because when you rewrite files, it is natural for each file to be independent.

## A range does not cross files

If a range that started in the first file does not meet its end, it continues into the next file without `-s`. With `-s`, it ends there.

```console
$ sed -n '/cherry/,/hello/p' fruits.txt hello.txt
cherry
date
elderberry
fig
grape
hello world
$ sed -s -n '/cherry/,/hello/p' fruits.txt hello.txt
cherry
date
elderberry
fig
grape
```

## Count the lines of each file

`-s` with `$=` prints the number of lines of each file. If you also print the file name with `F`, the output is close to that of `wc -l`.

```console
$ sed -s -n '$=' fruits.txt hello.txt
7
3
$ sed -s -n '$F;$=' fruits.txt hello.txt
fruits.txt
7
hello.txt
3
```

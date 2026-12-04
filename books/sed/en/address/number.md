# Line numbers and `$`

A line number is written as `N`.

```console
$ sed -n '3p' fruits.txt
cherry
$ sed '3d' fruits.txt | head -4
apple
banana
date
elderberry
```

Write `$` to select the last line, even when you do not know how many lines the input has.

```console
$ sed -n '$p' fruits.txt
grape
```

## `$` is the last line of all the files joined together

When you pass several files, sed treats them as one continuous input. Line numbers are counted straight through, and `$` refers only to the last line of the last file.

```console
$ sed -n '$p' fruits.txt hello.txt
goodbye world
$ sed -n '1p' fruits.txt hello.txt
apple
```

To restart the line numbers for each file and make `$` the last line of each file, add `-s`.

```console
$ sed -sn '$p' fruits.txt hello.txt
grape
goodbye world
$ sed -sn '1p' fruits.txt hello.txt
apple
hello world
```

## `first~step`: select at a fixed interval

`first~step` selects every *step* lines, starting at line *first*. It is handy for selecting odd or even lines.

```console
$ seq 10 | sed -n '1~2p'
1
3
5
7
9
$ seq 10 | sed -n '2~3p'
2
5
8
```

If you write 0 for `first`, the selected lines are the multiples of the step (for `0~4`, lines 4, 8, and so on).

```console
$ seq 10 | sed -n '0~4p'
4
8
```

`first~step` is a GNU sed extension. It is not part of POSIX, and it causes an error with `--posix`.

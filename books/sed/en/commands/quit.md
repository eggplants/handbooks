# `q` / `Q`: quit early

`q` prints the current line and then quits. `Q` quits without printing. Both accept an exit status as a number.

```console
$ sed 3q fruits.txt
apple
banana
cherry
$ sed 3Q fruits.txt
apple
banana
```

This gives the same result as `head -3`. When you want only the beginning of a huge file, `q` lets sed finish without reading the rest.

## Quit at the first line that meets a condition

`q` can be combined with a regular expression address.

```console
$ sed '/cherry/q' fruits.txt
apple
banana
cherry
$ sed -n '/cherry/{p;q}' fruits.txt
cherry
```

## Specify the exit status

If you write a number right after the command, it becomes sed's exit status. In a shell script, you can use it to report whether something was found.

```console
$ sed -n '/cherry/q0;$q1' fruits.txt; echo $?
0
$ sed -n '/zzz/q0;$q1' fruits.txt; echo $?
1
```

In the second example, `zzz` was not found even at the last line (`$`), so sed exited with 1.

**If you use `-i` and `q` together, the file gets shorter.** `-i` writes the output back to the file, so the lines that sed has not yet read when `q` ends the run disappear from the file. With `Q`, the last line that `q` would have printed disappears too.

```console
$ cp fruits.txt f.txt
$ sed -i 2q f.txt
$ cat f.txt
apple
banana
$ cp fruits.txt f.txt
$ sed -i 2Q f.txt
$ cat f.txt
apple
```

This can serve as a way to truncate a file partway through, but otherwise, do not use `q` in a script that uses `-i`.

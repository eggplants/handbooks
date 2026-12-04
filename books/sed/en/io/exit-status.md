# Exit status

You can see sed's exit status in the shell's `$?`.

| Value | Meaning |
|---|---|
| 0 | Finished normally |
| 1 | Invalid script (unknown command, syntax error, invalid regular expression, or use of an extension with `--posix`), or an invalid option |
| 2 | One or more input files could not be opened. The files that could be opened are processed as usual |
| 4 | A serious failure, such as an I/O error, that prevents processing from continuing. sed exits immediately |

## When an input cannot be opened

Even if some file cannot be read, sed processes the remaining files and returns exit status 2 at the end.

```console
$ sed -n '1p' nofile.txt fruits.txt; echo $?
sed: can't read nofile.txt: No such file or directory
apple
2
```

## When the script is invalid

```console
$ sed 'k' fruits.txt; echo $?
sed: -e expression #1, char 1: unknown command: 'k'
1
```

The message has the form `-e expression #1, char 1: ...` and shows which script, and at which character, the problem was found. For a file read with `-f`, the file name and line number are shown.

## When writing fails

```console
$ sed -n p fruits.txt > /dev/full; echo $?
sed: couldn't flush stdout: No space left on device
4
```

## Decide for yourself with `q` and `Q`

`q` and `Q` let you specify the exit status as a number. As in the example in [`q` / `Q`: quit early](../commands/quit.md), if you use the search result in a shell script's conditional, you can make it work much like `grep -q`.

```console
$ if sed -n '/cherry/q0;$q1' fruits.txt; then echo found; else echo missing; fi
found
```

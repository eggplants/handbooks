# Writing scripts

A short script such as `s/a/b/` can be written directly on the command line. As commands accumulate, the line becomes long and hard to read, so split it with `-e` or write the script in a file.

There are three ways to pass a script.

- The first argument: if you use neither `-e` nor `-f`, the first argument that is not an option is the script.
- `-e SCRIPT`: you can write it any number of times. The pieces are joined in the order written.
- `-f FILE`: reads the script from a file. You may mix it with `-e`.

```console
$ sed -n -e '2p' -e '$p' fruits.txt
banana
grape
```

You can also write them in the forms `--expression=SCRIPT` and `--file=FILE`.

## Separating and grouping commands

Instead of splitting with `-e`, you can separate commands with `;` or a newline; the result is the same. You can group commands with `{ }` and attach an address to the group (covered in [`!`: invert the condition](../address/negate.md)).

## Comments

Everything from `#` to the end of the line is a comment. You can write one after a command too. However, `a`, `i`, `c`, `r`, `w`, and similar commands take everything to the end of the line as their argument, so a `#` after them does not start a comment.

```console
$ sed -n '/hello/p # print' hello.txt
hello world
hello sed
```

## `#n`: specify `-n` on the first line of the script

If the first two characters of the script are `#n` and the line ends there, it is the same as giving `-n`.

```console
$ printf '#n\n/hello/p\n' > only.sed
$ sed -f only.sed hello.txt
hello world
hello sed
```

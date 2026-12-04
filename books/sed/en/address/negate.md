# `!`: invert the condition

Write `!` after an address, and the lines that do not match the address are selected.

```console
$ sed -n '2!p' fruits.txt
apple
cherry
date
elderberry
fig
grape
$ sed '/an/!d' fruits.txt
banana
```

The second example deletes the lines that do not contain `an`. That is, it keeps only the lines that do, so the result is the same as `sed -n '/an/p'`. You can use it with a range too.

```console
$ seq 5 | sed -n '2,4!p'
1
5
$ seq 3 | sed -n '$!p'
1
2
```

Whitespace before and after `!` is ignored, so `2 ! p` also works. You cannot write two `!` in a row.

```console
$ seq 3 | sed -n '2 ! p'
1
3
$ seq 3 | sed '1!!d'
sed: -e expression #1, char 3: multiple '!'s
```

## Group commands with `{}`

You can also attach an address to a block of commands enclosed in `{ }`. The commands in the block run only on the lines that match the address. You can write further addresses inside the block.

```console
$ seq 6 | sed -n '2,5{/3/!p}'
2
4
5
$ seq 4 | sed -n '2{p;p}'
2
2
```

The first example prints the lines among lines 2 through 5 that do not contain `3`. The second prints line 2 only, twice.

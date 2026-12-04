# `-z`: process NUL-separated data

Normally, sed treats a newline as the line separator. File names can contain newlines, so processing a list such as the result of `find` as newline-separated data breaks on unusual names. With `-z` (`--null-data`), the line separator becomes NUL (`\0`). You can combine it with `find -print0`, `sort -z`, and `xargs -0`.

```console
$ printf 'a\0b\0' | sed -z 's/^/>/' | tr '\0' '\n'
>a
>b
```

## Treat a whole file as one line

Ordinary text does not contain NUL, so with `-z` the whole input file becomes a single line. Instead of a loop with `N`, you can write a substitution that spans several lines directly.

```console
$ sed -z 's/\n/,/g' fruits.txt
apple,banana,cherry,date,elderberry,fig,grape,
```

The output ends with `,` because the last newline of the file was substituted too. The input had no NUL at the end, so the output gets no NUL either.

`^` and `$` match the start and end of the whole pattern space (here, the whole file).

```console
$ sed -z 's/^/[/;s/$/]/' hello.txt
[hello world
hello sed
goodbye world
]
```

The `]` is placed after the last newline.

## Process a list of file names safely

```console
$ printf 'a b.txt\0c.txt\0' | sed -z 's/\.txt$/.md/' | tr '\0' '\n'
a b.md
c.md
```

A file name that contains spaces or newlines is processed as a single item.

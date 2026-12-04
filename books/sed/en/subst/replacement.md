# `&` / `\1`: use the matched string in the replacement

In the replacement string, you can reuse the part that matched.

## `&`: the whole match

In the replacement, `&` stands for the whole matched string. To put a number in parentheses, do the following.

```console
$ echo 'item 42' | sed 's/[0-9][0-9]*/(&)/'
item (42)
```

To output `&` itself as a character, write `\&`.

```console
$ echo 'tom jerry' | sed 's/ /\&/'
tom&jerry
```

## `\1` through `\9`: parts grouped with parentheses

In a regular expression, a part enclosed in `\(` and `\)` is called a "group". In the replacement, `\1` stands for the string matched by the first group, and `\2` for the second group.

```console
$ echo 'Alice Smith' | sed 's/\(.*\) \(.*\)/\2, \1/'
Smith, Alice
```

Groups are numbered in the order their opening parentheses `\(` appear. With extended regular expressions (`-E`), the parentheses do not need backslashes.

```console
$ echo 'Alice Smith' | sed -E 's/(.*) (.*)/\2, \1/'
Smith, Alice
```

`\0`, like `&`, stands for the whole match.

```console
$ echo 'item 42' | sed 's/[0-9][0-9]*/<\0>/'
item <42>
```

## Newlines and special characters

In the replacement, `\n` stands for a newline.

```console
$ echo 'a,b,c' | sed 's/,/\n/g'
a
b
c
```

You can write a tab as `\t`. `\t` is a GNU sed extension, and in 4.10 `--posix` prints a warning when you use `\t` in a replacement.

You can also specify a character in hexadecimal or octal. `\x26` means `&`, but in the replacement of `s` it has no special meaning and becomes a plain `&` character.

```console
$ echo 'a b' | sed 's/ /\x26/'
a&b
```

If you write a backslash followed by a newline in the replacement, a newline itself is inserted.

```console
$ echo 'a,b' | sed 's/,/\
/'
a
b
```

# `/regexp/`: lines that match a pattern

`/regexp/` selects the lines whose pattern space (the line) contains a part that matches the regular expression. The whole line does not have to match.

```console
$ sed -n '/an/p' fruits.txt
banana
```

`banana` was selected because it contains `an`. The chapter [Regular expressions](../regex/README.md) explains how to write regular expressions.

## Delimiters other than `/`

A regular expression that contains paths becomes hard to read because of all the `\/` sequences that escape `/`. For the regular expression of an address, you can use the character after `\` as the delimiter and write `\%regexp%`.

```console
$ echo '/usr/bin/sed' | sed -n '\%^/usr%p'
/usr/bin/sed
```

When the delimiter character appears inside the regular expression, put a backslash before it to stand for the character itself.

```console
$ echo 'a,b' | sed -n '\,a\,b,p'
a,b
```

## `I`: ignore case

Put `I` after the closing `/` of the address, and the match ignores the difference between uppercase and lowercase.

```console
$ printf 'Error\nerror\nOK\n' | sed -n '/error/Ip'
Error
error
```

## An empty regular expression reuses the previous one

An empty regular expression, as in `//`, refers to the last regular expression used. Combined with the `s` command, it lets you avoid writing the same string as the address a second time.

```console
$ echo 'foo bar' | sed '/foo/s//X/'
X bar
```

Using `//` before any regular expression has been used causes an error. An `s//` after an address with `I` reuses that address's regular expression, `I` included.

```console
$ echo 'Foo' | sed '/foo/Is//X/'
X
$ echo 'foo' | sed 's//X/'
sed: -e expression #1, char 0: no previous regular expression
```

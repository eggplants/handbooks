# `y`: replace characters one-to-one

Like `tr`, `y/src/dst/` replaces characters by matching them one to one.

```console
$ echo 'hello' | sed 'y/el/ip/'
hippo
```

The original characters and the converted characters must be the same in number. If they differ, you get an error.

```console
$ echo 'あいう' | sed 'y/あい/アイ/'
アイう
$ echo 'あいう' | sed 'y/あい/ABC/'
sed: -e expression #1, char 13: 'y' command strings have different lengths
```

In a UTF-8 locale, Japanese characters are also treated as single characters.

Unlike `s`, `y` cannot use regular expressions. It cannot take a range (`a-z`) either, so you must list every character. `\n`, `\t`, and `\\` can be used.

```console
$ echo 'a b c' | sed 'y/ /\n/'
a
b
c
```

To convert between uppercase and lowercase, `s/.*/\U&/` is shorter than writing `y/abc.../ABC.../`.

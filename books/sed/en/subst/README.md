# `s`: substitution

`s` is the central command of sed. It is written as follows.

```text
s/regexp/replacement/flags
```

![In the pattern space, the part that matches the regular expression is swapped for the replacement string.](../images/substitute.svg)

It searches the pattern space for a part that matches the regular expression and swaps the part it finds for the replacement. The flags are optional. The delimiter is not fixed as `/`; the character right after `s` becomes the delimiter (covered in [`s`: substitute strings](../basics/substitute.md)).

When nothing matches, `s` does nothing. It is not an error either.

```console
$ echo 'hello' | sed 's/xyz/abc/'
hello
```

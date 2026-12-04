# Regular expressions

What `s` searches for, and the `/…/` of an address, are both "regular expressions". A regular expression is a notation for writing a string pattern concisely. You combine symbols that have special meanings: `.` is any single character, `*` is zero or more repetitions of the preceding item, and so on.

sed has two notations for regular expressions.

![In BRE, the symbols for groups and repetition need a backslash. In ERE, you write them as they are, without a backslash.](../images/bre-ere.svg)

The default, "basic regular expressions (BRE)", treats symbols such as `+`, `?`, `|`, and `(` as ordinary characters. To give them their special meaning, add a backslash, as in `\+`. With `-E` (or `-r`), you get "extended regular expressions (ERE)", where these symbols have their special meaning without a backslash.

```console
$ echo 'aaa' | sed 's/a\+/X/'
X
$ echo 'aaa' | sed -E 's/a+/X/'
X
$ echo 'a+' | sed 's/a+/X/'
X
```

In the last example, the `+` in BRE is treated as a character, so the pattern matched the two-character sequence `a+`.

In both notations, the match chosen is "the one that starts leftmost and, among those, the longest". When you apply `s/a*/X/` to `baaac`, the first match found is an empty match before the leading `b` (`a*` may match zero times).

```console
$ echo 'baaac' | sed 's/a*/X/'
Xbaaac
$ echo 'baaac' | sed 's/a\+/X/'
bXc
```

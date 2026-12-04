# BRE and ERE syntax

The table below summarizes how the symbols differ between the two notations.

| Meaning | BRE | ERE |
|---|---|---|
| Any single character | `.` | `.` |
| Zero or more repetitions of the preceding item | `*` | `*` |
| One or more repetitions of the preceding item | `\+` (GNU extension) | `+` |
| Zero or one of the preceding item | `\?` (GNU extension) | `?` |
| A specified number of repetitions | `\{n,m\}` | `{n,m}` |
| Group | `\(` and `\)` | `(` and `)` |
| Start and end of a line | `^`, `$` | `^`, `$` |

The `|` that means "either" is written `a\|b` in BRE (a GNU extension) and `a|b` in ERE.

```console
$ echo 'cat dog bird' | sed 's/cat\|dog/PET/g'
PET PET bird
$ echo 'cat dog bird' | sed -E 's/cat|dog/PET/g'
PET PET bird
```

## Positions of `*` / `^` / `$`

In BRE, a `*` at the start of an expression is a literal `*`. `^` has its special meaning only at the start of an expression, and `$` only at the end. In any other position, they are treated as ordinary characters.

```console
$ echo 'a*b' | sed 's/*/X/'
aXb
$ echo 'a^b$c' | sed 's/a^b$c/X/'
X
```

In ERE, `^` and `$` have their special meaning wherever they appear.

## Use a special symbol as a literal character

To match a symbol with a special meaning as an ordinary character, escape it with a backslash. In BRE, you escape `.`, `*`, `[`, `^`, `$`, and `\`; in ERE, `+`, `?`, `(`, `)`, `{`, `}`, and `|` are added to these.

```console
$ echo '1.5' | sed 's/\./,/'
1,5
$ echo '(a)' | sed -E 's/\(a\)/X/'
X
```

## Repeat counts

`{n}` means exactly n times, `{n,}` means n or more times, and `{n,m}` means between n and m times.

```console
$ echo 'aaaaa' | sed -E 's/a{2,3}/X/'
Xaa
$ echo 'aaaaa' | sed 's/a\{2\}/X/g'
XXa
```

## Backreferences work inside the regular expression too

`\1` through `\9` work inside the regular expression as well as in the replacement. Each one matches the same string that its group matched earlier, so you can use it to find a doubled character.

```console
$ echo 'hello book' | sed -n 's/\(.\)\1/<\1\1>/gp'
he<ll>o b<oo>k
```

In ERE too, a backreference is written `\1` (a GNU sed extension).

```console
$ echo 'hello book' | sed -E 's/(.)\1/<&>/g'
he<ll>o b<oo>k
```

# `RS` / `FS`: change the record and field separators

A log has one entry per line, but in an address book, entries are separated by blank lines, and one entry can span several lines. Change the separator variables, and you can read both in the same way.

## `FS`: the field separator

The default of `FS` is a single space. This special value treats a run of spaces or tabs as one separator and ignores spaces at the beginning and end of a line.

If you put a single character other than a space into `FS`, each occurrence of that character is a separator. Two or more characters make it a regular expression, and an empty string (`""`) makes every character a field.

```console
$ echo ' a  b ' | gawk '{ print NF }'
2
$ echo ' a  b ' | gawk -F'[ ]' '{ print NF }'
5
$ gawk 'BEGIN { FS = "" } { print $2, NF }' <<< 'あいう'
い 3
```

In the second command, `-F'[ ]'` is a regular expression that uses a single space as the separator. Consecutive separators create empty fields, and empty fields also appear outside the spaces at the beginning and end of the line, so `NF` is 5.

A change to `FS` takes effect from the next record that is read. The record already read has been split with the old `FS`.

```console
$ echo 'a:b' | gawk '{ FS = ":"; print $1 }'
a:b
$ printf 'a:b\nc:d\n' | gawk '{ FS = ":"; print $1 }'
a:b
c
```

## `RS`: the record separator

The default of `RS` is a newline. Set it to a single character, and that character becomes the record separator.

```console
$ printf 'a,b;c\n' | gawk -v RS=';' '{ print NR ": " $0 } END { print "end" }'
1: a,b
2: c

end
```

**The last record keeps its trailing newline.** In this example, the record `c` consists of `c` and a newline, and `print` adds another newline, so one extra blank line appears before the `end` that `END` prints.

If you set `RS` to an empty string, gawk enters "paragraph mode," in which blank lines separate records. In this mode, newlines also separate fields, in addition to `FS`.

```console
$ printf 'p1 l1\np1 l2\n\np2 l1\n' | gawk -v RS= '{ print NR ": " NF " fields, first=" $1 }'
1: 4 fields, first=p1
2: 2 fields, first=p2
```

## `RS` as a regular expression: `RT`

In gawk, when `RS` is two or more characters, it is treated as a regular expression. The text that actually matched the separator goes into the variable `RT`.

```console
$ printf 'a1b22c333d' | gawk -v RS='[0-9]+' '{ print $0, "RT=" RT }'
a RT=1
b RT=22
c RT=333
d RT=
```

The last record has no separator after it, so `RT` is empty.

## Rewriting fields: `OFS` and the rebuilding of `$0`

When you assign a value to a field, gawk joins the fields again with the output field separator `OFS` and rebuilds `$0`. Just writing `$1 = $1` replaces the separators with `OFS`.

```console
$ echo 'a  b   c' | gawk '{ $1 = $1; print }'
a b c
$ echo 'a,b,c' | gawk -F, -v OFS=';' '{ $1 = $1; print }'
a;b;c
```

Assigning to `NF` changes the number of fields. If you reduce it, the trailing fields are cut off; if you increase it, empty fields are added.

```console
$ echo 'a b c d' | gawk '{ NF = 2; print; print NF }'
a b
2
$ echo 'a b c' | gawk '{ $5 = "e"; print; print NF }'
a b c  e
5
```

## Caution: `$0` after `$1 = $1` is joined with `OFS`

If you run `$1 = $1` on a line read with `-F,`, the output separator becomes `OFS`. Unless you have set `OFS`, it is a space, and the line does not stay comma-separated.

```console
$ echo 'a,b' | gawk -F, '{ $1 = $1; print }'
a b
$ echo 'a,b' | gawk -F, -v OFS=, '{ $1 = $1; print }'
a,b
```

# `match` / `gensub` / `patsplit`: extract the results of a regular expression

You want to rearrange the date `2026-12-04` in a log into `04/12/2026`. `sub()`, which replaces part of a string, can reuse only the whole match (as `&`), not the parts you group with parentheses. For jobs such as extracting parts and rearranging them, use the third argument of `match()` and `gensub()`, both of which gawk provides.

## `sub()` / `gsub()`: replace

`sub(regexp, replacement, target)` replaces the first match, and `gsub()` replaces all matches. Both return the number of replacements. If you omit the target, `$0` is used. In the replacement, `&` stands for the matched string.

```console
$ gawk 'BEGIN { s = "foo bar foo"; n = sub(/foo/, "[&]", s); print n, s; m = gsub(/foo/, "X", s); print m, s }'
1 [foo] bar foo
2 [X] bar X
```

To write a literal `&`, write `\\&`.

```console
$ gawk 'BEGIN { s = "a.b"; gsub(/\./, "\\&", s); print s }'
a&b
```

## `match()`: position and extraction of parts

`match(string, regexp)` returns the position of the first match and sets `RSTART` (the position) and `RLENGTH` (the length). If nothing matches, it returns 0 and `RLENGTH` becomes -1.

```console
$ gawk 'BEGIN { print match("foobar", /o+/), RSTART, RLENGTH; print match("x", /y/), RSTART, RLENGTH }'
2 2 2
0 0 -1
```

If you pass an array as the third argument, the parenthesized parts go into `array[1]`, `array[2]`, and so on, in order. `array[0]` is the whole match.

```console
$ gawk 'BEGIN { print match("xxabc", /(a)(b)(c)/, m), m[0], m[1], m[3], m[1, "start"] }'
3 abc a c 3
```

`array[n, "start"]` and `array[n, "length"]` give the position and length of each part.

## `gensub()`: replace while reusing parts

`gensub(regexp, replacement, how, target)` returns the resulting string and does not modify the original target. In the replacement, `\\1` and `\\2` stand for the parenthesized parts. For "how," pass `"g"` (all matches) or a number that says which match to replace.

```console
$ echo "2026-12-04" | gawk '{ print gensub(/([0-9]+)-([0-9]+)-([0-9]+)/, "\\3/\\2/\\1", 1) }'
04/12/2026
$ gawk 'BEGIN { print gensub(/(a+)(b+)/, "\\2\\1", "g", "aabb abab"); print gensub(/o/, "0", 2, "foo boo") }'
bbaa baba
fo0 boo
```

If you omit the target, it applies to `$0`.

## `patsplit()`: split by shape, not by separator

`patsplit(string, array, regexp, separator-array)` splits by the shape of the fields, in the same way as `FPAT`. The parts that match go into the array, and the strings between them go into the array of the fourth argument.

```console
$ gawk 'BEGIN { print patsplit("a1b22c", parts, /[0-9]+/, seps); print parts[1], parts[2], seps[0] "|" seps[1] "|" seps[2] }'
2
1 22 a|b|c
```

# `b` / `t` / `T`: labels and branching

A sed script runs from top to bottom. Labels and branches let you change that flow.

`:label` defines a label. `b label` jumps to that label. A `b` with the label name omitted jumps to the end of the script (the end of the cycle).

```console
$ seq 5 | sed -n '/3/b;p'
1
2
4
5
```

A line that contains 3 goes to the end of the script through `b`, so `p` does not run.

## `t`: branch if a substitution succeeded

`t label` branches to the label if an `s` has succeeded since the last input line was read (or since the previous `t` ran). If no `s` has succeeded, it does not branch. In the form `:a;s/…/…/;ta`, you can write a loop that "repeats until nothing can be substituted".

```console
$ echo 'a,b,c' | sed ':a;s/,/;/;ta'
a;b;c
```

`s/,/;/` substitutes only one match per run, but because `ta` goes back after every success, everything is eventually substituted. This example could be done with `s/,/;/g`. A loop is needed for processing in which the result of one substitution becomes the clue for the next, like thousands separators.

```console
$ echo 1234567 | sed ':a;s/\B[0-9]\{3\}\>/,&/;ta'
1,234,567
```

It looks for the last three digits of a number (`[0-9]\{3\}\>`) that are not immediately preceded by a word boundary (`\B`), and puts a comma before them. With each substitution, the comma moves three digits to the left. When nothing can be substituted any more, the loop ends.

## `T`: branch if a substitution did not succeed

`T` is the opposite of `t`: it branches if no `s` has succeeded since the last input line was read.

```console
$ printf 'ab\ncd\n' | sed 's/a/X/;T;s/$/!/'
Xb!
cd
```

Only the line that contains `a` was printed with a `!` added. Because `T` has no label, a line where the substitution did not succeed jumps to the end of the cycle and is printed as it is.

## Where a label name ends

In GNU sed, a label name ends at `;`, a space or tab, `}`, `#`, or the end of the line. So you can follow a label with `;` and another command, as in `:a;N;$!ba`, and put a `}` right after it, as in `/x/{b end}`. These are GNU sed extensions.

POSIX sed does not let you follow `:`, `b`, or `t` with `;` and another command. BSD sed reads everything up to the end of the line as the label name, so a `;` or `}` after a label becomes part of the name. In a script that must be portable, put a newline or an `-e` boundary after a label, as in `-e ':a' -e 'N' -e '$!ba'`.

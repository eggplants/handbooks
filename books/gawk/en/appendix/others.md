# Differences from `mawk` and BusyBox awk

The command named `awk` is not always gawk. On Debian-based systems, `mawk` can be installed as `awk`, and on systems that use BusyBox, the BusyBox awk can be. The results below come from running gawk scripts on them unchanged. In the environment used here, `mawk` is 1.3.4 (20260302) and BusyBox is 1.38.0.

## Telling the implementations apart

```console
$ mawk -W version | head -1
mawk 1.3.4 20260302
$ busybox awk 2>&1 | head -1
BusyBox v1.38.0 (Ubuntu 1:1.38.0-3ubuntu4) multi-call binary.
$ gawk --version | head -1
GNU Awk 5.4.2, API 4.1, PMA Avon 8-g1, (GNU MPFR 4.2.2, GNU MP 6.3.0)
```

## When a `gawk` function is missing

`mawk` does not know gawk's functions, so it stops with an error.

```console
$ mawk 'BEGIN { n = split("c a b", x); asort(x); print x[1] }'
mawk: line 2: function asort never defined
$ mawk 'BEGIN { print typeof(x) }'
mawk: line 2: function typeof never defined
$ mawk 'BEGIN { print gensub(/a/, "b", "g", "aa") }'
mawk: line 2: function gensub never defined
```

The BusyBox awk has `gensub()` but not `typeof()`.

```console
$ busybox awk 'BEGIN { print gensub(/a/, "b", "g", "aa") }'
bb
$ busybox awk 'BEGIN { print typeof(x) }'
awk: cmd. line:1: Call to undefined function
```

## Behavior that changes silently

When a program stops with an error, you can at least notice it. The cases that need care are those where the behavior changes without an error.

**In `mawk`, `BEGINFILE` is not a special pattern but an ordinary variable.** An uninitialized variable is false, so the action of `BEGINFILE { print "x" }` never runs, and no error appears.

```console
$ gawk 'BEGINFILE { print "start" } FNR == 1' staff.txt
start
alice 4.00 10
$ mawk 'BEGINFILE { print "start" } FNR == 1' staff.txt
alice 4.00 10
```

`mawk` does not give special treatment to gawk-specific escapes such as `\s`, either.

```console
$ echo 'a b  c' | gawk '{ gsub(/\s+/, "_"); print }'
a_b_c
$ echo 'a b  c' | mawk '{ gsub(/\s+/, "_"); print }'
a b  c
```

## Counting Japanese characters

In `mawk` and the BusyBox awk, `length()` returns the number of bytes, not characters, even in a UTF-8 locale.

```console
$ gawk 'BEGIN { print length("あいう") }'
3
$ mawk 'BEGIN { print length("あいう") }'
9
$ busybox awk 'BEGIN { print length("あいう") }'
9
```

## When an extension option is missing

`mawk` does not accept gawk options such as `--csv`.

```console
$ mawk --csv '{ print NF }' quoted.csv
mawk: not an option: --csv
```

## Writing scripts that run anywhere

If you use only features that POSIX awk has (patterns and actions, `getline`, `printf`, arrays, `sub()` / `gsub()` / `match()`, `split()`, `substr()`, and so on), a script is more likely to run on gawk, `mawk`, and BusyBox alike. If you use gawk extensions, name `gawk` explicitly in the shebang and do not write `awk`. You can check whether gawk is installed with `command -v gawk`.

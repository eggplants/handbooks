# What `gawk` is

While you chain `grep`, `cut`, and `sort` in shell pipelines, you eventually run into a job like this: for the lines where one column has a given value, add up another column. Stacking more commands makes that job awkward to write. The awk language lets you write it as a single command.

gawk is the GNU Project's implementation of awk. It is written in C and licensed under the GNU General Public License, version 3 or later (GPLv3+). The source is published at <https://git.savannah.gnu.org/git/gawk.git>, and development takes place at <https://savannah.gnu.org/projects/gawk>. Arnold Robbins has maintained it since the end of 1993.

## History of awk

The name awk comes from the initials of its designers, Alfred V. Aho, Peter J. Weinberger, and Brian W. Kernighan. The first version was written at AT&T Bell Laboratories in 1977. A new version in 1985 added user-defined functions, multiple inputs, and regular expressions built at run time. The POSIX standard later clarified the specification of awk.

Paul Rubin wrote gawk in 1986, and Jay Fenlason finished it. David Trueman and Arnold Robbins then made it compatible with the new awk. According to the README of gawk 5.4.2, gawk is upward compatible with Brian Kernighan's awk and mostly conforms to the 2024 POSIX standard. The features added beyond the standard are the subject of the last chapter of Part 2, [`gawk` extensions](../ext/README.md).

| Version | Main features added |
|---|---|
| 4.0 (2011) | A debugger (`--debug`) that steps through an awk program one line at a time |
| 5.3.0 | `--csv`: read CSV files |
| 5.4.0 | MinRX became the default regular expression engine |

## Pairs of patterns and actions

An awk program is a series of pairs: a condition (the pattern) followed by an action in curly braces. gawk reads the input one line (a record) at a time and runs the action only on the lines for which the pattern is true.

```console
$ gawk '$9 >= 500 { print $1, $7 }' access.log
198.51.100.7 /api/login
```

`$9 >= 500` is the pattern, and it selects the lines whose ninth column is 500 or more. `{ print $1, $7 }` is the action, and it prints the first and seventh columns. If you omit the pattern, every line is processed; if you omit the action, the whole line is printed.

## Other implementations of awk

Besides gawk, awk has implementations such as Brian Kernighan's awk (BWK awk), `mawk`, and the awk in BusyBox. Which implementation answers to the command name `awk` depends on the system. On the Ubuntu system where this book was written, `awk` pointed to `mawk`.

Scripts that use features only gawk has (`gensub()`, `BEGINFILE`, `PROCINFO`, and so on) do not run on other awks. For that reason, this book writes `gawk`, not `awk`, in examples that use gawk features. The appendix [Differences from `mawk` and BusyBox awk](../appendix/others.md) reports the differences found by running the examples.

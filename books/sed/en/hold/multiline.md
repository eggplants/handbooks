# `n` / `N` / `D` / `P`: work with multiple lines

## `n`: move on to the next line

`n` prints the pattern space (unless `-n` is given), then reads the next line into the pattern space. The commands after it run on the new line.

```console
$ seq 5 | sed -n 'n;p'
2
4
$ seq 5 | sed 'n;d'
1
3
5
```

The first example prints only the even-numbered lines, and the second prints only the odd-numbered lines.

If there is no line left for `n` to read, GNU sed prints the pattern space (unless `-n` is given) and exits without running the remaining commands.

## `N`: append the next line to the pattern space

`N` reads the next line and appends it to the end of the pattern space, with a newline in between. Unlike `n`, it does not print the current line.

```console
$ printf 'a\nb\nc\nd\n' | sed 'N;s/\n/+/'
a+b
c+d
```

Each pair of lines was joined and printed.

**Running `N` on the last line means the input has run out.** In GNU sed, an `N` with no line to read prints the pattern space and exits. When the number of lines is odd, the last line is printed without the rest of the script running. POSIX specifies that sed exits without printing anything in this case, and you get that behavior with `--posix` or by setting the environment variable `POSIXLY_CORRECT`.

```console
$ seq 3 | sed N
1
2
3
$ seq 3 | sed --posix N
1
2
```

It is customary to write `$!N` so that `N` does not run on the last line.

## Join all lines into one line

Keep appending to the pattern space with `$!N` up to the last line, then replace the newlines at the end. The loop needs `b` (branch).

```console
$ seq 4 | sed ':a;N;$!ba;s/\n/,/g'
1,2,3,4
```

`:a` is a label, and `$!ba` means "if this is not the last line, go back to label `a`". [`b` / `t` / `T`: labels and branching](branch.md) explains labels and branching.

## `P` and `D`: work with the first line of the pattern space

`P` prints the pattern space up to the first newline. `D` deletes up to the first newline. If the pattern space has no newline, it acts like `d`. If it has one, it leaves the rest in the pattern space and restarts the cycle from the beginning without reading a new line.

Combining these two with `N` lets you write processing that "keeps the most recent two lines in the pattern space while moving forward one line at a time". Here is `uniq`, which removes adjacent duplicate lines.

```console
$ printf 'a\na\nb\nb\nb\nc\n' | sed '$!N;/^\(.*\)\n\1$/!P;D'
a
b
c
```

It works as follows.

1. `$!N` appends the next line, making the pattern space two lines.
2. If the two lines are not the same (`^\(.*\)\n\1$`), `P` prints the first line.
3. `D` deletes the first line and restarts the cycle from the line that remains. On the restart, `N` appends the next line.

In the last cycle, `$!N` does not run, and the one line left in the pattern space is printed by autoprint.

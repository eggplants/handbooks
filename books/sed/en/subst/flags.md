# Flags: change the scope and behavior of a substitution

Write the flags after the last `/` of `s`. You can write several flags in a row.

## `g`: replace all matches

With `g`, every match in the line is replaced.

```console
$ echo 'aaa' | sed 's/a/b/g'
bbb
```

## Number: replace only the Nth match

If you write a number, only the Nth match is replaced.

```console
$ echo 'aaaa' | sed 's/a/b/3'
aaba
```

Combine a number with `g`, and the Nth match and all those after it are replaced.

```console
$ echo 'aaaa' | sed 's/a/b/2g'
abbb
```

## `p`: print the substituted line

`p` prints the pattern space when a substitution happens. Combined with `-n`, it prints only the lines where a substitution happened.

```console
$ sed -n 's/apple/APPLE/p' fruits.txt
APPLE
```

## `I` / `i`: ignore case

With `I`, the match ignores the difference between uppercase and lowercase letters. The lowercase `i` does the same thing.

```console
$ echo 'Hello' | sed 's/hello/X/I'
X
```

## `M` / `m`: multiline mode

When the pattern space holds several lines, for example after the `N` command, `M` makes `^` and `$` match the start and end of each line. Normally they match only the start and end of the whole pattern space.

```console
$ printf 'a\nb\n' | sed 'N;s/^b/X/'
a
b
$ printf 'a\nb\n' | sed 'N;s/^b/X/M'
a
X
```

Even with `M`, you can still refer to the start of the whole pattern space with `` \` `` and its end with `\'`.

## `w file`: write the substituted line to a file

If you write a file name after `w`, the lines where a substitution happened are written to that file.

```console
$ sed -n 's/an/AN/w out.txt' fruits.txt
$ cat out.txt
bANana
```

Everything up to the end of the line becomes the file name. For that reason, you cannot follow a `w` flag with another command after a `;`. If you specify `/dev/stdout`, the lines are written to standard output.

## `e`: run the result of the substitution as a command

`e` runs the pattern space after the substitution as a shell command and replaces the pattern space with its output.

```console
$ echo 'x' | sed 's/x/echo yo/e'
yo
```

It runs an external command, so do not use it with input you cannot trust. With `--sandbox`, a script that contains `e` is rejected before it runs.

```console
$ echo 'x' | sed --sandbox 's/x/echo yo/e'
sed: -e expression #1, char 13: e/r/w commands disabled in sandbox mode
```

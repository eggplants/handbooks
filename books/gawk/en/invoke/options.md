# `-f` / `-v` / `-F`: pass a program, variables, and a separator

Instead of searching your shell history for the summary conditions every time, you want to keep the program in a file. You also want to change a variable's value from outside, without editing the program. The options for this are `-f`, `-v`, and `-F`.

| Option | Description |
|---|---|
| `-f file`, `--file=file` | Read the program from a file. You can give it any number of times |
| `-e 'program'`, `--source='program'` | Pass the program as an argument. Can be combined with `-f` |
| `-v var=value`, `--assign=var=value` | Assign a value to a variable before `BEGIN` |
| `-F separator`, `--field-separator=separator` | Set the field separator (`FS`) |
| `--` | Stop reading options from here on |

## `-f`: read the program from a file

Write the program in `report.awk` and pass it with `-f`. The file needs neither single quotes nor escaping.

```console
$ cat > report.awk <<'EOF'
# Compute the total overtime pay
$3 > 0 { n++; total += $3 * $2 * 1.25 }
END { print n, total }
EOF
$ gawk -f report.awk staff.txt
3 248.75
```

You can give `-f` any number of times, and the files are concatenated in the order given. Use this to keep function definitions in a separate file.

```console
$ cat > lib.awk <<'EOF'
function double(x) { return x * 2 }
EOF
$ cat > main.awk <<'EOF'
BEGIN { print double(21) }
EOF
$ gawk -f lib.awk -f main.awk
42
```

When the file name contains no slash, gawk searches the directories listed in the environment variable `AWKPATH`, in order. The default `AWKPATH` contains the current directory and the directory of the `awk` library that gawk ships with. Use `-e` to mix a short program with `-f` files.

```console
$ gawk -f lib.awk -e 'BEGIN { print double(4) }'
8
```

## `-v`: pass a variable

A variable passed with `-v` is already assigned before the action of `BEGIN` runs. Use it to change a threshold or a separator from outside the program.

```console
$ gawk -v min=4.2 '$2 >= min { print $1 }' staff.txt
carol
erin
```

gawk interprets backslashes in the value as escape sequences. If you write `-v 'sep=\t'`, the value contains a tab character.

```console
$ gawk -v 'x=a\tb' 'BEGIN { print x }'
a	b
```

## `var=value` in the position of a file

A `var=value` written where a file would go is assigned just before gawk starts reading the file that follows it. Even the same file can be read with a different value each time.

```console
$ gawk '{ print x, $1 }' x=1 staff.txt x=2 members.tsv | sed -n '1p;6p'
1 alice
2 name
```

While `-v` assigns before `BEGIN`, this form is not assigned until gawk reaches its position in the file list. It is therefore not visible inside `BEGIN`.

## `-F`: change the field separator

`-F` sets the built-in variable `FS`. If the separator is a single character, gawk uses that character itself as the separator. If it is two or more characters, gawk treats it as a regular expression.

```console
$ gawk -F, 'NR > 1 { print $2 }' sales.csv | head -2
east
west
$ gawk -F'[ ,]+' '{ print $2 }' <<< 'a, b  c'
b
```

**Passing only `t` to `-F` does not give you a tab.** gawk reads `-Ft` as meaning that the character `t` is the separator. To split on tabs, write `-F'\t'`.

```console
$ printf 'a\tb c\n' | gawk -Ft '{ print $2 }'

$ printf 'a\tb c\n' | gawk -F'\t' '{ print $2 }'
b c
```

If the separator is a single character, it is used as it is, even when it is a regular expression metacharacter such as `|` or `.`.

```console
$ gawk -F'|' '{ print $2 }' <<< 'a|b|c'
b
$ gawk -F. '{ print $2 }' <<< 'a.b.c'
b
```

## `--`: end of options

When you write the program directly on the command line, an argument such as `-n` after the program is passed to the program as it is. When you pass the program from a file with `-f`, `-n` is read as gawk's own option (`--non-decimal-data`) and does not enter `ARGV`. To pass an argument that starts with `-` to the program, write it after `--`. The `--` marks the end of gawk's options.

```console
$ cat > args.awk <<'EOF'
BEGIN { for (i = 1; i < ARGC; i++) print i, ARGV[i] }
EOF
$ gawk -f args.awk -n foo
1 foo
$ gawk -f args.awk -- -n foo
1 -n
2 foo
```

A script that uses a shebang loses `-n` for the same reason. [Shebang and `ARGV`: write a script that takes arguments](script.md) explains the workaround.

## Caution: a missing file stops the program partway

If a file to read does not exist, gawk stops with a fatal error, and the exit status is 2. To check for the existence of files as you go, use `BEGINFILE`, which is explained in [`BEGINFILE` / `ENDFILE`: run an action for each file](../input/files.md).

```console
$ gawk '{ print }' nofile.txt; echo "exit status: $?"
gawk: fatal: cannot open file `nofile.txt' for reading: No such file or directory
exit status: 2
```

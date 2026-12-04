# `test` / `expr`: evaluate conditions, calculate

```console
$ test -f file.txt; echo $?
0
$ test -d file.txt; echo $?
1
$ test -e nosuch; echo $?
1
$ test -s data.txt && echo 'not empty'
not empty
$ test -s file.txt || echo 'empty'
empty
$ test -r file.txt -a -w file.txt; echo $?
0
$ [ -d dir ] && echo 'dir'
dir
```

`test` returns the truth of an expression as its exit status (0 for true, 1 for false), and `[` is the same command as `test`, with `]` required as its last argument. You check the file type with `-f` (regular file), `-d` (directory), `-e` (exists), `-L` (symbolic link), and `-s` (not empty), permissions with `-r`, `-w`, and `-x`, and which file is newer with `-nt` and `-ot`.

## Comparing strings and numbers

```console
$ test "abc" = "abc"; echo $?
0
$ test "abc" != "abd"; echo $?
0
$ test -z ""; echo $?
0
$ test -n "x"; echo $?
0
$ test 10 -gt 9; echo $?
0
$ test 10 \> 9; echo $?
1
$ test "10" \> "9"; echo $?
1
```

Strings are compared with `=`, `!=`, `-z` (empty), and `-n` (not empty), and numbers with `-eq`, `-ne`, `-lt`, `-le`, `-gt`, and `-ge`. **`\>` is not a numeric comparison; it compares strings in dictionary order.** The last two examples above are both false (1). The string `10` is judged smaller than `9` because its first character, `1`, comes before `9` in dictionary order.

**When a variable can be empty, always quote it.** Without quotes, the empty variable expands to nothing, and the expression becomes `test = x`. `test` treats this as an invalid expression and exits with status 2.

```console
$ v=''; test $v = x; echo $?
test: missing argument after ‘x’
2
$ v=''; test "$v" = x; echo $?
1
```

## `expr`: integer arithmetic and string handling

```console
$ expr 3 + 4
7
$ expr 10 / 3
3
$ expr 10 % 3
1
$ expr 3 \* 4
12
$ expr length "hello"
5
$ expr substr "hello" 2 3
ell
$ expr "hello world" : 'hello \(.*\)'
world
$ expr 5 = 5
1
```

`expr` does integer arithmetic and string handling (`length`, `substr`, `index`, and regular-expression matching with `:`). Write `*` as `\*` so that the shell does not expand it. When the result of the expression is 0 or empty, the exit status is 1. Combined with `set -e`, this causes unexpected aborts.

```console
$ expr 1 - 1; echo $?
0
1
$ expr 1 - 1 || echo 'failed'
0
failed
```

The shell builtin `$(( ))` can also do integer arithmetic and has no exit-status problem, so use it for integer arithmetic. You need `expr` only for features that `$(( ))` lacks, such as matching with `:`.

## `true` / `false`: always succeed, always fail

`true` always returns 0, and `false` always returns 1. Use them for an infinite loop such as `while true; do ...; done`, or to ignore an error, as in `cmd || true`.

## In uutils

The examples listed here produce the same output in uutils as in GNU.

```console
$ test 10 \> 9; echo $?
1
$ expr 3 \* 4
12
$ expr "hello world" : 'hello \(.*\)'
world
$ expr substr "hello" 2 3
ell
$ [ -d dir ] && echo 'dir'
dir
```

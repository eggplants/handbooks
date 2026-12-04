# Exit status

A command returns one integer from 0 to 255 when it finishes. In the shell you can read it with `$?`. 0 means success and anything else means failure; the meaning of each number is defined by each command. `&&`, `||`, and `if` branch on this value.

```console
$ ls /nosuch; echo $?
ls: cannot access '/nosuch': No such file or directory
2
$ cat /nosuch; echo $?
cat: /nosuch: No such file or directory
1
$ test -f /nosuch; echo $?
1
$ test; echo $?
1
$ sort --foo 2>/dev/null; echo $?
2
```

`ls` returns 2 when a file is not found, and `cat` returns 1. `test` returns 1 when the condition is false, and `test` with no arguments is false. `sort` returns 2 when an option is wrong.

## Commands that distinguish kinds of failure

Some commands do more than report a result as 0 or 1: they use different numbers for different reasons for failure.

| Command | Exit status |
|---|---|
| `timeout` | 124 on timeout, 125 if `timeout` itself fails, 126 if the command cannot be run, 127 if it is not found |
| `env`, `nohup`, `nice`, `stdbuf`, `chroot` | 126 if the command is found but cannot be run, 127 if it is not found |
| `expr` | 1 if the result is empty or 0, 2 if the expression is invalid |

```console
$ timeout 1 sleep 5; echo $?
124
$ timeout 1 nosuchcmd; echo $?
timeout: failed to run command ‘nosuchcmd’: No such file or directory
127
$ env nosuchcmd 2>/dev/null; echo $?
127
$ expr 1 - 1; echo $?
0
1
$ expr 1 +; echo $?
expr: syntax error: missing argument after ‘+’
2
```

The 124 for a timeout can be told apart from the 0 or 1 that the command itself returns.

## `&&` / `||`: branch on the exit status

```console
$ test -d /tmp && echo "there is /tmp"
there is /tmp
$ test -d /nosuch || echo "no /nosuch"
no /nosuch
$ mkdir out && cd out && pwd
/home/alice/work/out
```

## In uutils

Exit statuses have the same values as in GNU. Even where the messages differ, what a script reads is the number.

```console
$ ls /nosuch; echo $?
ls: cannot access '/nosuch': No such file or directory
2
$ cat /nosuch; echo $?
cat: /nosuch: No such file or directory
1
$ timeout 1 sleep 5; echo $?
124
$ expr 1 +; echo $?
expr: syntax error: missing argument after '+'
2
```

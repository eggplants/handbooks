# `timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: control execution

## `timeout`: limit the running time

```console
$ timeout 1 sleep 5; echo $?
124
$ timeout 2 sleep 0.1; echo $?
0
$ (timeout -s KILL 1 sleep 5) 2>/dev/null; echo $?
bash:    21 Killed                     ( timeout -s KILL 1 sleep 5 ) 2> /dev/null
137
$ timeout --preserve-status 1 sleep 5; echo $?
143
$ (timeout -k 1 1 sh -c 'trap "" TERM; sleep 5') 2>/dev/null; echo $?
bash:    31 Killed                     ( timeout -k 1 1 sh -c 'trap "" TERM; sleep 5' ) 2> /dev/null
137
$ timeout 1s sleep 1m; echo $?
124
```

`timeout DURATION COMMAND` stops the command after the given time. The duration can have a suffix: `s`, `m`, `h`, or `d`. When the time runs out, the exit status is 124. `-s` specifies the signal to send to stop the command (`TERM` by default), and `-k` specifies how long to wait before sending `KILL` if the command still has not exited. With `--preserve-status`, the exit status is the command's own (for a command killed by a signal, 128 plus the signal number) instead of 124.

**`timeout` cannot stop a program that ignores `TERM`.** In that case, add `-k`. The fifth example above stops an `sh` that ignores `TERM` with `KILL` after 1 second, and the exit status is 137 (128 + 9).

## `sleep`: wait

```console
$ sleep 0.2; echo done
done
$ sleep 1m 1s & kill $!; wait $! 2>/dev/null; echo $?
143
```

`sleep` waits for the given time. You can use decimals such as `0.2` and the units `s`, `m`, `h`, and `d`, and multiple arguments are added together.

## `env`: run a command with a modified environment

```console
$ env FOO=bar sh -c 'echo $FOO'
bar
$ FOO=1 BAR=2 env | grep -E '^(FOO|BAR)='
BAR=2
FOO=1
$ env -i sh -c 'env | wc -l'
1
$ env -u HOME sh -c 'echo ${HOME-unset}'
unset
$ env -C / pwd
/
$ env -S 'echo a b'
a b
$ printenv HOME
/home/alice
$ printenv NOSUCH; echo $?
1
```

`env` runs a command with changed environment variables. Add variables by listing `NAME=VALUE`, remove one with `-u NAME`, and clear everything with `-i`. `-C DIR` changes to a directory before running. `-S` splits a string at spaces into a command and its arguments; use it to pass several arguments in a shebang (`#!/usr/bin/env -S cmd opt`). `printenv` prints the value of an environment variable.

A shebang such as `#!/usr/bin/env python3` searches `PATH` for the executable, so it works even when the location of the executable differs between environments.

## `nice` / `nohup` / `stdbuf`: priority, surviving a disconnect, buffering

```console
$ nice
0
$ nice -n 5 nice
5
$ nohup sh -c 'echo hi' 2>&1
hi
$ ls nohup.out
ls: cannot access 'nohup.out': No such file or directory
$ stdbuf -oL sh -c 'echo line'
line
```

`nice -n N` runs a command with a lower priority (the larger `N`, the lower the priority). `nice` with no arguments prints the current value. `nohup` runs a command so that it does not terminate when the terminal is closed (`SIGHUP`), and when standard output is a terminal, it writes the output to `nohup.out`. The example above captures the output with a pipe, so `nohup.out` is not created and `hi` appears as it is. `stdbuf` changes the buffering mode of the standard streams. `-oL` makes standard output line-buffered. Use it to avoid delayed output when connected to a pipe.

## In uutils

`timeout`, `env`, `nice`, and `stdbuf` produce the same output in the examples listed here. uutils 0.13.0 (the glibc build) includes `stdbuf`.

```console
$ timeout 1 sleep 5; echo $?
124
$ timeout --preserve-status 1 sleep 5; echo $?
143
$ env -i sh -c 'env | wc -l'
1
$ env -S 'echo a b'
a b
$ nice -n 5 nice
5
$ stdbuf -oL sh -c 'echo line'
line
```

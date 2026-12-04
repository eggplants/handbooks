# `system()` / `|&`: talk to other commands

You want to call a shell command from a gawk program. If you only need its output on the screen, use `system()`. If you want to capture the result in a variable, use `getline`. If you want to give it input and receive the result, use `|&`, which is unique to gawk.

## `system()`: run a command

`system("command")` runs the command and returns its exit status.

```console
$ gawk 'BEGIN { r = system("exit 3"); print "status", r; r = system("true"); print r }'
status 3
0
```

To keep the outputs from mixing, gawk flushes its own buffers completely before it runs a command with `system()`.

```console
$ gawk 'BEGIN { print "first"; system("echo second"); print "third" }'
first
second
third
```

## `|&`: two-way pipes

Combine `command |& getline` and `print |& command`, and you can give input to one command and read its output. This pair is called a "coprocess." For example, you can hand lines to `sort` and read back the sorted result.

```console
$ gawk 'BEGIN { cmd = "sort"; print "b" |& cmd; print "a" |& cmd; close(cmd, "to"); while ((cmd |& getline line) > 0) print "got", line; close(cmd) }'
got a
got b
```

`sort` produces no result until its input ends. So `close(cmd, "to")` closes only the input side to `sort`, which tells it that the input is over. After that, gawk reads from the output side.

## Caution: a coprocess does not finish reading until you close its input

A command that reads all of its input before producing output, such as `sort`, makes `getline` wait forever unless you call `close(cmd, "to")`. Check how the command behaves before you use it.

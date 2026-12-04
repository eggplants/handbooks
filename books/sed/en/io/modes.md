# `--posix` / `--sandbox`: restrict behavior

## `--posix`: disable GNU extensions

`--posix` disables all GNU sed extensions and makes sed behave closer to the POSIX specification. When you write a script that must also run on other implementations, you can use it to check that you have not used any extensions.

```console
$ echo 'aaa' | sed 's/a\+/X/'
X
$ echo 'aaa' | sed --posix 's/a\+/X/'
sed: warning: using "\+" in the 's' command is not portable
aaa
```

With extensions disabled, the `\+` in the second example is treated as the character `+` and does not match `aaa`. Version 4.10 warns that you used `\+`, which is not portable. Extension commands are also errors.

```console
$ echo x | sed --posix 'F'
sed: -e expression #1, char 1: unknown command: 'F'
```

`--posix` also makes GNU behavior that conflicts with POSIX follow POSIX, such as `N` exiting without printing on the last line ([`n` / `N` / `D` / `P`: work with multiple lines](../hold/multiline.md)).

## `POSIXLY_CORRECT`: align only the behavior that differs from POSIX

If you set the environment variable `POSIXLY_CORRECT`, only those GNU extensions that conflict with POSIX behave as POSIX specifies. Extension syntax remains usable.

```console
$ seq 3 | POSIXLY_CORRECT=1 sed N
1
2
```

## `--sandbox`: forbid file access and command execution

With `--sandbox`, a script that contains the commands `e`, `r`, or `w` (and the corresponding `R`, `W`, and the `e` and `w` flags of `s`) is rejected before it runs. This lets you guarantee that sed reads only the input files named on the command line and runs no external programs.

```console
$ echo x | sed --sandbox 'w out'
sed: -e expression #1, char 1: e/r/w commands disabled in sandbox mode
$ echo x | sed --sandbox 's/x/y/'
y
```

On a system that runs scripts entered by users, be careful about where scripts come from, and add `--sandbox`. However, `-i` is not forbidden. Rewriting the input files is possible even inside the sandbox.

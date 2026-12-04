# `@namespace` / `--sandbox`: namespaces and restricted execution

When you pull in a library of functions written by someone else, functions and variables with the same name can collide. gawk has namespaces, which prefix names and keep them in separate spaces. When you run a program you received from outside, `--sandbox` can restrict what it is allowed to do.

## `@namespace`: separate namespaces

After you write `@namespace "name"`, the functions you define and the variables that are not special go into that namespace. From outside, refer to them as `name::identifier`.

```console
$ cat > lib.awk <<'EOF'
@namespace "mylib"
function double(x) { return x * 2 }
EOF
$ cat > use.awk <<'EOF'
@include "lib.awk"
BEGIN { print mylib::double(21) }
EOF
$ gawk -f use.awk
42
```

A `@namespace` applies until the next `@namespace`. A file pulled in with `@include` is treated as if it began with `@namespace "awk"`. To pull in a file under the namespace of the including file, use `@nsinclude`.

Inside a namespace, a variable written as `counter` is named `acme::counter`. If you return to the standard namespace `awk`, you can see that `counter` and `acme::counter` are different variables.

```console
$ gawk '@namespace "acme"
BEGIN { counter = 5; print counter, acme::counter }
@namespace "awk"
BEGIN { print counter + 0, acme::counter }'
5 5
0 5
```

gawk's built-in variables, such as `NF`, `NR`, and `ENVIRON`, and built-in functions, such as `length()`, are treated as belonging to the `awk` namespace no matter which namespace you are in.

## `--sandbox`: restrict what a program can do

With `--sandbox` (`-S`), you can no longer use `system()`, redirection in `print` and `printf` (`>`, `>>`, `|`), reading files or commands with `getline`, or loading extensions with `@load`. It is a safeguard for running a program you received from outside.

```console
$ gawk --sandbox 'BEGIN { system("echo hi") }'
gawk: cmd. line:1: fatal: 'system' function not allowed in sandbox mode
$ gawk --sandbox 'BEGIN { print "x" > "/tmp/zz" }'
gawk: cmd. line:1: fatal: redirection not allowed in sandbox mode
$ gawk --sandbox '{ print $1 }' staff.txt | head -2
alice
bob
```

Processing that reads input files and writes to standard output works as before.

**Under `--sandbox`, the only files you can read are those given on the command line at startup.** Adding a new file name to `ARGV` inside `BEGIN` is also restricted.

```console
$ gawk --sandbox 'BEGIN { ARGV[1] = "staff.txt"; ARGC = 2 } { n++ } END { print n }' nofile
gawk: cmd. line:1: fatal: cannot add a new file (staff.txt) to ARGV in sandbox mode
```

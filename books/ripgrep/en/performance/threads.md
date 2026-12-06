# `-j` / `RIPGREP_THREADS`: set the number of threads

`rg` runs the search on multiple threads in parallel. By default, the number of threads is the smaller of the number of available cores and 12. You can specify the number with `-j` (`--threads`).

```console
$ rg --debug TODO 2>&1 | rg -o 'using [0-9]+ thread.*'
using 8 thread(s)
$ rg -j 2 --debug TODO 2>&1 | rg -o 'using [0-9]+ thread.*'
using 2 thread(s)
```

The environment where this was run had 8 cores. `--debug` prints the number of threads used.

`-j 1` makes it one thread. Use it on a shared server when you do not want to affect other processes. `-j 0` returns to the default decision.

## `RIPGREP_THREADS`: set it with an environment variable

If you put a number in the environment variable `RIPGREP_THREADS`, it is the same as adding `-j`. If you write `--threads=N` in the configuration file, it is handled the same way as `-j` on the command line.

```console
$ RIPGREP_THREADS=2 rg --debug TODO 2>&1 | rg -o 'using [0-9]+ thread.*'
using 2 thread(s)
$ RIPGREP_THREADS=2 rg -j 4 --debug TODO 2>&1 | rg -o 'using [0-9]+ thread.*'
using 4 thread(s)
```

`-j` on the command line takes precedence over the environment variable. If the environment variable is `0`, the default decision applies. If you put in a value that cannot be read as a number, it causes an error.

```console
$ RIPGREP_THREADS=abc rg TODO; echo "exit=$?"
rg: invalid RIPGREP_THREADS value: "abc": invalid digit found in string
exit=2
```

## When there is only one thread

In the following cases, there is only one thread even if you specify `-j` or `RIPGREP_THREADS`.

- When you search just one file (there is nothing that can be parallelized)
- When you specify a sort order with `--sort` or `--sortr`

```console
$ rg --debug TODO README.md 2>&1 | rg -o 'using [0-9]+ thread.*'
using 1 thread(s)
$ rg --sort path --debug TODO 2>&1 | rg -o 'using [0-9]+ thread.*'
using 1 thread(s)
```

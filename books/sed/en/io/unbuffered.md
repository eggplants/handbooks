# `-u`: stream output without waiting

For efficiency, sed reads its input in chunks and writes its output in chunks. When you process a file, this causes no problem. But when you connect it to a command that keeps producing output indefinitely, such as `tail -f`, nothing appears on the screen until enough output has accumulated, so it looks delayed.

With `-u` (`--unbuffered`), sed reads only as much input as it needs and writes its output line by line.

```sh
tail -f access.log | sed -u 's/GET/get/'
```

## Do not read too much input

`-u` affects more than the output. When sed exits with `q`, whatever it had read into its buffer disappears with it. If you want another command to go on reading the rest of the input, you need `-u`.

```console
$ printf 'a\nb\nc\n' | (sed 1q; echo 'rest:'; cat)
a
rest:
$ printf 'a\nb\nc\n' | (sed -u 1q; echo 'rest:'; cat)
a
rest:
b
c
```

In the first example, without `-u`, `b` and `c` were read into sed and vanished with it, so nothing reached `cat`. In the second example, with `-u`, sed read only one line, and `cat` read the rest.

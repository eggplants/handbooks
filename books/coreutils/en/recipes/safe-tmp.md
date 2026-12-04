# Updates that stay intact if interrupted

A script that rewrites a configuration file crashed halfway. If the file is left half written, the next program that reads it breaks.

```console
$ tmp=$(mktemp ./app.conf.XXXXXX) && sed 's/80/8080/' app.conf > "$tmp" && mv "$tmp" app.conf; cat app.conf
port=8080
```

Create a temporary file in the same directory with `mktemp`, and replace the original with `mv` once the new file is complete. Within one file system, `mv` just changes a name and finishes instantly, so a reader sees only the old contents or only the new contents. If you create the file in `/tmp`, it may land on a different file system; then `mv` becomes a copy and this property is lost.

## Making cleanup reliable with `trap`

```sh
#!/bin/sh
set -eu
tmp=$(mktemp ./app.conf.XXXXXX)
trap 'rm -f "$tmp"' EXIT
sed 's/80/8080/' app.conf > "$tmp"
mv "$tmp" app.conf
trap - EXIT
```

`trap '...' EXIT` deletes the temporary file however the script ends, even on an error. After `mv` has succeeded, `trap - EXIT` cancels the trap.

## Preserving permissions

`mktemp` creates files with permissions 600. To carry over the permissions of the file being replaced, use `chmod --reference`.

```console
$ chmod 644 app.conf; ls -l app.conf | cut -d' ' -f1
-rw-r--r--
$ tmp=$(mktemp ./app.conf.XXXXXX); echo 'port=9090' > "$tmp"; ls -l "$tmp" | cut -d' ' -f1
-rw-------
$ chmod --reference=app.conf "$tmp" && mv "$tmp" app.conf; ls -l app.conf | cut -d' ' -f1
-rw-r--r--
```

## In uutils

The commands used here produce the same output in uutils as in GNU.

```console
$ tmp=$(mktemp ./app2.conf.XXXXXX); echo x > "$tmp"; chmod --reference=app.conf "$tmp"; ls -l "$tmp" | cut -d' ' -f1; rm "$tmp"
-rw-r--r--
```

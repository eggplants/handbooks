# Rewrite multiple files at once

You want to change every `port=8080` in the `.conf` files under `src` to `port=80`.

## Check the change before rewriting

Before you add `-i`, use `diff` to see what will change. `<(…)` is bash and zsh syntax that passes the output of a command as if it were a file.

```console
$ diff src/a.conf <(sed 's/^port=8080$/port=80/' src/a.conf)
1c1
< port=8080
---
> port=80
```

## `find` and `xargs`

```console
$ find src -name '*.conf' -print0 | xargs -0 sed -i 's/^port=8080$/port=80/'
$ grep -r '^port' src | sort
src/a.conf:port=80
src/my file.conf:port=80
src/sub/c.conf:port=80
```

The combination of `-print0` and `xargs -0` passes file names that contain spaces (`my file.conf`) intact. If you leave it to `xargs` without `-print0`, `my file.conf` is split into the two names `my` and `file.conf`.

## Narrow down with `grep -l`, then rewrite

There is no need to rewrite files where no substitution happens. `-i` recreates the file even when no substitution happens, so its modification time changes. To target only the files that match, use `grep -l`.

```console
$ cp -r src src2
$ grep -rlZ 'host=localhost' src2 | xargs -0 sed -i 's/host=localhost/host=example.com/'
$ grep -r 'host=' src2 | sort
src2/a.conf:host=example.com
```

`-Z` makes NUL the separator between file names, matching `xargs -0`.

## Keep backups

When you use `-i` on many files, keep backups. With `-i.bak`, the original files remain with the `.bak` suffix.

```console
$ find src2 -name '*.conf' -print0 | xargs -0 sed -i.bak 's/^debug=true$/debug=false/'
$ find src2 -name '*.bak' | sort
src2/a.conf.bak
src2/my file.conf.bak
src2/sub/c.conf.bak
```

No matter how many files you pass to a single `sed -i`, line numbers and ranges are counted per file, because `-i` includes `-s`. The result is the same as rewriting the files one at a time.

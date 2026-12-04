# `-H` / `-L` / `-P`: symbolic link handling

A symbolic link is a small file that points to the name of another file or directory. A command that walks a directory tree recursively has to decide, when it meets a link, whether to handle the link itself or the target it points to.

```console
$ ls -l
total 0
lrwxrwxrwx 1 alice alice  4 Nov  3 09:00 link -> real
drwxr-xr-x 3 alice alice 60 Nov  3 09:00 real
$ ls link
sub
$ ls -l link
lrwxrwxrwx 1 alice alice 4 Nov  3 09:00 link -> real
$ ls -l link/
total 0
drwxr-xr-x 2 alice alice 60 Nov  3 09:00 sub
```

`ls link` prints the contents of the directory that `link` points to. `ls -l link`, however, prints the link itself on one line. With a trailing `/`, it is treated as a directory.

## `-H` / `-L` / `-P`: choose which links to follow

When `chmod`, `chown`, and `chgrp` are used with `-R`, these three options choose which links to follow. `cp -R`, `du`, and `ls` have options with the same names. If you give more than one, the last one takes effect.

| Option | Behavior |
|---|---|
| `-P` | Do not follow links. This is the default |
| `-H` | Follow only links given directly on the command line |
| `-L` | Follow every link encountered |

![Links followed by -P, -H, and -L](../images/symlink-options.svg)

```console
$ mkdir copy1 copy2 copy3
$ cp -RP link copy1/
$ cp -RH link copy2/
$ cp -RL link copy3/
$ stat -c '%F: %n' copy1/link copy2/link copy3/link
symbolic link: copy1/link
directory: copy2/link
directory: copy3/link
$ du -s link
0	link
$ du -sH link
4	link
$ du -sL link
4	link
```

By default, `cp -R` copies the link itself. With `-H` and `-L`, the contents of the target are copied, and the copy becomes an ordinary directory. Likewise, `du` counts the size of the link itself (0) with `-P`, and the size of the target with `-H` and `-L`.

`ls` is a little different. `ls link` without `-l` automatically follows links on the command line. With `-l`, it does not follow them unless you add `-H` or `-L`.

```console
$ ls -lH link
total 0
drwxr-xr-x 2 alice alice 60 Nov  3 09:00 sub
$ ls -lL link
total 0
drwxr-xr-x 2 alice alice 60 Nov  3 09:00 sub
```

**Combining `-L` with `-R` is not safe.** While a command is walking a directory tree, an attacker can place a link that points to an arbitrary location, and the operation is then carried out there. The documentation also warns against uses such as `chown -R -L`.

## Changing the link itself

`-H`, `-L`, and `-P` decide how far links are followed. Separately, there are options that choose whether to change the link itself or the target it points to (`--dereference`, `-h`). Without `-h`, `chmod` and `chown` change the target of the link.

```console
$ chmod 700 link; ls -ld real link
lrwxrwxrwx 1 alice alice  4 Nov  3 09:00 link -> real
drwx------ 3 alice alice 60 Nov  3 09:00 real
$ stat -c '%N %F' link
link -> real symbolic link
$ stat -L -c '%N %F' link
link directory
```

**If you pass `rm` a link with a trailing `/`, the link is not removed.** It is treated as a directory, and an error occurs.

```console
$ rm link/
rm: cannot remove 'link/': Is a directory
$ rm link
$ ls
copy1
copy2
copy3
real
```

## In uutils

`cp -RH` gives a different result from GNU.

```console
$ mkdir copy4; ln -s real link; cp -RH link copy4/; ls -l copy4
cp: 'link' -> 'copy4/link': Is a directory
total 0
-rw------- 1 alice alice 0 Dec  4 13:35 link
```

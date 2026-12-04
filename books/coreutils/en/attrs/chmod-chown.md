# `chmod` / `chown` / `chgrp`: change permissions and ownership

```console
$ ls -l run.sh | cut -d' ' -f1
-rw-r--r--
$ chmod u+x run.sh; ls -l run.sh | cut -d' ' -f1
-rwxr--r--
$ chmod 755 run.sh; ls -l run.sh | cut -d' ' -f1
-rwxr-xr-x
$ chmod go-rwx run.sh; ls -l run.sh | cut -d' ' -f1
-rwx------
$ chmod -R a+rX pub; stat -c '%A %n' pub pub/a
drwxr-xr-x pub
-rw-r--r-- pub/a
$ chmod --reference=run.sh pub/a; stat -c '%a' pub/a
700
$ chmod -v 600 run.sh
mode of 'run.sh' changed from 0700 (rwx------) to 0600 (rw-------)
```

Permissions are set separately for the owner (`u`), the group (`g`), and others (`o`), each with three rights: read (`r`), write (`w`), and execute (`x`). `chmod` accepts both symbolic notation such as `u+x` (add), `go-rwx` (remove), and `a=rw` (set), and octal numbers such as `755`. `r` is 4, `w` is 2, and `x` is 1; add them to get one digit.

![How the 9 permission bits map to octal digits](../images/mode-bits.svg)

`-R` applies the change recursively to directories. **Uppercase `X` grants execute permission only to directories and to files that already have it.** `chmod -R a+rX` is widely used because it does not make files executable by accident while letting people traverse directories.

## Telling apart the reasons a file cannot run

```console
$ chmod 644 run.sh; ./run.sh; echo $?
bash: ./run.sh: Permission denied
126
$ chmod 000 run.sh; cat run.sh; echo $?
cat: run.sh: Permission denied
1
$ chmod 755 run.sh; ./run.sh
hi
```

Without execute permission, you get `Permission denied` (126). Without read permission, even `cat` fails. The `x` on a directory is the permission to enter it and to reach the files inside.

## `chown` / `chgrp`: owner and group

Changing the owner normally requires `root` privileges. An ordinary user can use `chown` only to change the group of their own file to a group they belong to.

```console
$ id -un; id -gn
alice
alice
$ chown alice run.sh; echo $?
0
$ chown alice:alice run.sh; echo $?
0
$ chgrp alice run.sh; echo $?
0
$ chown root run.sh; echo $?
chown: changing ownership of 'run.sh': Operation not permitted
1
```

`chown USER:GROUP` changes the owner and the group together, and `chgrp` changes only the group. The combinations of `-R` with `-h`, `-H`, and `-L` were covered in [`-H` / `-L` / `-P`: symbolic link handling](../common/symlinks.md).

**An ordinary user cannot change the owner of a file to a different user, even for their own file.** The last example above (`chown root`) tries to hand the user's own file over to `root` and fails for lack of permission.

## In uutils

`chmod` and `chown` give the same output. What differs is the error message for a group that does not exist: the quotation marks are `‘…’` in GNU and `'…'` in uutils.

```console
$ chmod 750 run.sh; stat -c '%a' run.sh
750
$ chmod -v 600 run.sh
mode of 'run.sh' changed from 0750 (rwxr-x---) to 0600 (rw-------)
$ chown root run.sh; echo $?
chown: changing ownership of 'run.sh': Operation not permitted
1
$ chgrp nosuchgroup run.sh; echo $?
chgrp: invalid group: 'nosuchgroup'
1
```

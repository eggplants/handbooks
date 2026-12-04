# `stat` / `touch`: inspect in detail, change timestamps

```console
$ stat -c 'Access: %x' proj/Makefile
Access: 2026-11-02 12:30:00.000000000 +0000
$ stat -c 'Modify: %y' proj/Makefile
Modify: 2026-11-02 12:30:00.000000000 +0000
$ stat -c '%n %s %a %U' proj/Makefile
proj/Makefile 38 644 alice
$ stat -c '%A %h %y' proj/Makefile
-rw-r--r-- 1 2026-11-02 12:30:00.000000000 +0000
$ stat -f -c '%T' .
tmpfs
$ stat --printf='%n: %F\n' proj proj/Makefile
proj: directory
proj/Makefile: regular file
```

With no format option, `stat` prints all the attributes of a file (size, inode, permissions, owner, and four times). Of the four times, `Access` is the time of the last read, `Modify` is the time the contents last changed (the one `ls -l` shows), `Change` is the time of the last change including attributes (permissions and owner), and `Birth` is the creation time. The example above extracts only `Access` and `Modify`. `-c` specifies a format, and you can combine `%s` (size), `%a` (permissions in octal), `%U` (owner), `%y` (modification time), and so on. `-f` examines the file system instead.

## `touch`: change times, create empty files

```console
$ touch new.txt; stat -c '%s' new.txt
0
$ touch -d '2026-11-03 09:00:00' new.txt; stat -c '%y' new.txt
2026-11-03 09:00:00.000000000 +0000
$ touch -r proj/Makefile new.txt; stat -c '%y' new.txt
2026-11-02 12:30:00.000000000 +0000
$ touch -d '2 days ago' -r proj/Makefile new.txt; stat -c '%y' new.txt
2026-10-31 12:30:00.000000000 +0000
$ touch -t 202611030900 -r proj/Makefile new.txt
touch: cannot specify times from more than one source
Try 'touch --help' for more information.
$ touch -d '2 days ago' new.txt; test new.txt -nt proj/Makefile && echo newer || echo older
newer
$ touch -c nosuch; ls nosuch
ls: cannot access 'nosuch': No such file or directory
$ touch -a -d '2026-11-03 09:00:00' new.txt; stat -c '%x' new.txt
2026-11-03 09:00:00.000000000 +0000
```

`touch FILE` creates an empty file if it does not exist, and sets the modification time to now if it does. `-d` also accepts natural phrasing such as `2 days ago`. `-t` takes `[[CC]YY]MMDDhhmm[.ss]`, and `-r FILE` copies the times of another file. `-t` cannot be given together with `-d` or `-r`, and fails as in the example above. `-d` and `-r` can be given together, and a relative time in `-d` such as `2 days ago` is counted from the time of the `-r` file instead of from now. `-c` does not create the file. `-a` changes only the access time, and `-m` changes only the modification time.

## Comparing which file is newer

When you decide what to do based on which file is newer, as `make` does, use `-nt` and `-ot` of `test`, or `find -newer`.

```console
$ test proj/src/util.c -nt proj/src/main.c && echo "util.c is newer"
util.c is newer
```

## In uutils

The errors differ when `-t` is given together with `-d` or `-r`. As in the example above, GNU prints `cannot specify times from more than one source` on one line and adds `Try 'touch --help' for more information.` after it. uutils prints a multi-line message that explains the argument combination. The `-d` and `-r` combination and `stat` give the same output as GNU.

```console
$ touch -t 202611030900 -r proj/Makefile new.txt
error: the argument '-t <STAMP>' cannot be used with '--reference <FILE>'

For more information, try '--help'.
$ touch -d '2 days ago' -r proj/Makefile new.txt; stat -c '%y' new.txt
2026-10-31 12:30:00.000000000 +0000
$ stat -c '%n %s %a %U' proj/Makefile
proj/Makefile 38 644 alice
$ stat -f -c '%T' .
tmpfs
```

# `df` / `du`: free space and disk usage

When someone says the disk is full, first use `df` to see which file system is full, then use `du` to find which directories in it are large.

```console
$ df -h .
Filesystem      Size  Used Avail Use% Mounted on
tmpfs            64M  352K   64M   1% /home/alice/work
$ df -h --output=source,size,used,avail,pcent,target .
Filesystem      Size  Used Avail Use% Mounted on
tmpfs            64M  352K   64M   1% /home/alice/work
$ df -i .
Filesystem      Inodes IUsed   IFree IUse% Mounted on
tmpfs          1944861     7 1944854    1% /home/alice/work
$ df -T .
Filesystem     Type  1K-blocks  Used Available Use% Mounted on
tmpfs          tmpfs     65536   352     65184   1% /home/alice/work
```

`df` prints the size, used space, free space, usage percentage, and mount point of each file system. `-h` uses human-readable units (based on 1024), and `-H` uses units based on 1000. `-i` shows inode usage, `-T` shows the file system type, and `--output` selects the columns to print. If you pass a path as an argument, only the file system that contains that path is shown.

## `du`: usage per directory

```console
$ du data
52	data/b
296	data/a
348	data
$ du -h data
52K	data/b
296K	data/a
348K	data
$ du -sh data
348K	data
$ du -h --max-depth=1 data
52K	data/b
296K	data/a
348K	data
$ du -a data
52	data/b/small
52	data/b
296	data/a/big
296	data/a
348	data
$ du -ch data/a data/b
296K	data/a
52K	data/b
348K	total
$ du --apparent-size -b data/a/big
300000	data/a/big
$ du -h data | sort -h | tail -n 3
52K	data/b
296K	data/a
348K	data
```

`du` walks a directory recursively and prints disk usage. `-s` prints only the total, and `--max-depth=N` (`-d N`) goes down at most N levels. `-a` includes files, and `-c` prints a grand total at the end. `--apparent-size` counts the apparent size of files instead of the blocks on disk.

**`du` prints the space a file occupies on disk, not the size of the file.** Because it rounds up to units of 4 KiB blocks, even a small file shows as 4 KiB. A sparse file shows up much smaller than it looks.

```console
$ truncate -s 10M sparse; ls -l sparse | cut -d' ' -f5; du -h sparse; du -h --apparent-size sparse
10485760
0	sparse
10M	sparse
```

## Finding large directories

```console
$ du -h --max-depth=1 . | sort -hr | head -n 4
352K	.
348K	./data
$ du -x -h --max-depth=1 . | sort -hr | head -n 3
352K	.
348K	./data
```

`du -h --max-depth=1 | sort -hr | head` is the standard way to find large directories. `-x` does not cross into other file systems.

## When deleting files does not free space

If a process keeps a file open, the data remains until the process closes it, even after you remove the name with `rm`. When the usage shown by `df` does not go down and the total from `du` falls short of it, suspect this situation. Look for files that are still open with a command such as `lsof +L1`.

## In uutils

The examples listed here produce the same output in uutils as in GNU.

```console
$ df -h --output=source,size,used,avail,pcent,target .
Filesystem      Size  Used Avail Use% Mounted on
tmpfs            64M  352K   64M   1% /home/alice/work
$ df -i .
Filesystem      Inodes IUsed   IFree IUse% Mounted on
tmpfs          1944861     8 1944853    1% /home/alice/work
$ du -h --max-depth=1 data
52K	data/b
296K	data/a
348K	data
$ du -sh data
348K	data
$ du --apparent-size -b data/a/big
300000	data/a/big
```

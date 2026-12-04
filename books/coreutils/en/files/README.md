# Working with files

You create, move, and delete files. These operations change the relationship between directories and files. Once you see that they change not a file's "contents" but the relationship between a "name" and what it points to (an inode), one diagram explains why `mv` is fast, what `ln` means, and why `rm` sometimes does not give back disk space.

![The relationship between names, inodes, and data](../images/inode.svg)

```console
$ ls -i access.log
2 access.log
$ ln access.log hard.log
$ ls -i access.log hard.log
2 access.log
2 hard.log
$ mv hard.log moved.log
$ ls -i moved.log
2 moved.log
```

`ls -i` prints the inode number. A second name created with `ln` has the same inode number. Within one file system, `mv` does not copy the contents; it only changes the name.

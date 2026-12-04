# `ln`: create links

You want to give a file another name. `ln` creates two kinds of links.

```console
$ ln orig.txt hard.txt
$ ln -s orig.txt soft.txt
$ ls -i orig.txt hard.txt soft.txt
2 hard.txt
2 orig.txt
3 soft.txt
$ stat -c '%F: %n' orig.txt hard.txt soft.txt
regular file: orig.txt
regular file: hard.txt
symbolic link: soft.txt
$ stat -c '%h %n' orig.txt
2 orig.txt
$ rm orig.txt; cat hard.txt
data
$ cat soft.txt
cat: soft.txt: No such file or directory
```

`ln SRC DEST` creates a hard link. It has the same inode number as the original, and whichever name you delete, you can still read the contents through the other. The data is deleted only when all of its names are gone. `ln -s` creates a symbolic link (a signpost pointing to another name). A link remembers only the **path** of its target, so it breaks when the original is deleted.

![A hard link points to the same inode; a symbolic link points to a name](../images/ln-kinds.svg)

A hard link can be made only to a file within the same file system, and not to a directory. A symbolic link has neither restriction.

## `-s`: a relative path is read from where the link is

```console
$ ln -s ../target.txt a/b/rel
$ cat a/b/rel
x
$ ln -s a/target.txt rel2; mv rel2 a/b/; cat a/b/rel2
cat: a/b/rel2: No such file or directory
```

**The relative path of a symbolic link is resolved from the directory that contains the link.** It is not resolved from the current directory. In the second example, the link was written relative to the current directory at the time it was created and was then moved, so it breaks.

## Overwriting and verbose output

```console
$ ln -sf a/target.txt force.txt; ln -sf a/b force.txt; readlink force.txt
a/b
$ ln -sv a/target.txt verbose.txt
'verbose.txt' -> 'a/target.txt'
$ ln -r -s a/target.txt a/b/relpath; readlink a/b/relpath
../target.txt
$ ln -sn a/target.txt cur.txt
```

`-f` removes an existing destination and creates the link again. `-v` prints what it does, and `-r` writes the target of `-s` as a path relative to the link's location. `-n` does not treat the destination as a directory even when it is a symbolic link to a directory.

## In uutils

Creating links works the same way. What differs is the error message: for a failed hard link, uutils also shows the name of the original.

```console
$ ln -sv a/target.txt verbose2.txt
'verbose2.txt' -> 'a/target.txt'
$ ln -r -s a/target.txt a/b/relpath2; readlink a/b/relpath2
../target.txt
$ ln orig2.txt hard.txt
ln: failed to create hard link 'hard.txt': File exists
$ ln orig2.txt hard.txt
ln: failed to create hard link 'hard.txt' => 'orig2.txt': File exists
```

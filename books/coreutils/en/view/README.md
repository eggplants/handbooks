# Viewing file contents

You want to see only the end of a log. You want to number the lines of a configuration file. You want to find out what a binary contains. Commands for viewing the contents of a file fall into those that print the whole file, those that extract part of it, those that count, and those that read its bytes.

As in the previous chapter, the examples in this chapter use the following `access.log` and the small project `proj`.

```console
$ wc -l access.log
12 access.log
$ ls -R proj
proj:
Makefile
README.md
docs
src

proj/docs:
usage.txt

proj/src:
main.c
util.c
```

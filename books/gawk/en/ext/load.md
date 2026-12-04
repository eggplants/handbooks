# `@load`: use extension libraries

Getting information about a file, reading the contents of a directory, sleeping: the awk language alone cannot do these. gawk makes them possible by loading extensions written in C at run time.

## Bundled extensions

A standard build includes the following extensions.

| Extension | Functions it adds |
|---|---|
| `filefuncs` | `stat()`, `chdir()`, `fts()`, and others: file information and directories |
| `readfile` | `readfile()`: read a whole file as a string |
| `readdir` | Lets you read the contents of a directory with `getline` |
| `ordchr` | `ord()`, `chr()`: convert between characters and character codes |
| `time` | `gettimeofday()`, `sleep()` |
| `fnmatch` | `fnmatch()`: match file name patterns |
| `rwarray` | `writea()`, `reada()`: save and restore arrays |
| `intdiv` | `intdiv()`: quotient and remainder of an integer division |
| `inplace` | The implementation of `-i inplace` |
| `fork` | `fork()`, `wait()`, and others |
| `revoutput`, `revtwoway` | Samples for writing extensions that replace the handling of output |

## Loading with `@load`

Write `@load "name"` at the top of the program, or add `-l name` (`--load`) on the command line. gawk searches for extensions in the directories listed in the environment variable `AWKLIBPATH`.

```console
$ gawk '@load "filefuncs"
BEGIN { r = stat("staff.txt", info); print r, info["size"], info["type"] }'
0 64 file
$ gawk '@load "readfile"
BEGIN { s = readfile("dup.txt"); print length(s) }'
39
$ gawk -l ordchr 'BEGIN { print ord("A"), chr(97), ord("あ") }'
65 a 12354
```

`stat()` puts the file's information in an array and returns 0 on success. `ord("あ")` returns the character code, 12354.

## Saving an array and restoring it later

`writea()` of `rwarray` saves an array to a binary file, and `reada()` reads it back.

```console
$ gawk '@load "rwarray"
BEGIN { a["x"] = 1; a["y"] = 2; writea("dump.bin", a); delete a; reada("dump.bin", a); print length(a), a["y"] }'
2 2
```

## Integer division

`intdiv()` returns the quotient and the remainder as integers, in an array.

```console
$ gawk '@load "intdiv"
BEGIN { intdiv(17, 5, r); print r["quotient"], r["remainder"] }'
3 2
```

## When loading fails

If you try to load an extension that cannot be found, gawk stops with an error.

```console
$ gawk '@load "nonexist"
BEGIN { }'
gawk: cmd. line:1: error: cannot open shared library `nonexist' for reading: No such file or directory
```

Under `--sandbox`, `@load` is not available. The API for writing your own extensions is described in the chapter "Writing Extensions for gawk" of the gawk manual.

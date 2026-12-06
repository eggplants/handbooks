# `--binary` / `-a`: handle binary files

When you search files that people do not read, such as images and compressed files, meaningless characters can appear in the terminal and mess up the display. `rg` regards a file that contains a NUL byte as binary and, by default, leaves it out of the search.

If a NUL byte is near the start of the file, the decision is easy, but it can also be at the end of a large file. So the binary handling of `rg` has three states.

| State | Option | Behavior |
|---|---|---|
| Default | None | Stops searching when it finds a NUL byte. If there was a match before that, it warns that it stopped |
| Binary mode | `--binary` | Keeps searching even after a NUL byte, but stops when a match is found and reports only that a match existed |
| Text mode | `-a` (`--text`) | Turns off the binary check and searches every file as text |

## Default

A file found while walking a directory is, by default, no longer searched from the moment a NUL byte is found. `assets/blob.dat` does not match even though `alpha` is written in it, because of the NUL byte.

```console
$ rg alpha assets; echo "exit=$?"
exit=1
```

For a file where the NUL byte comes after the matching lines, `rg` prints the matching lines and then warns that it stopped. The next file has the numbers from 1 to 30000, one per line, and a NUL byte at the end.

```console
$ rg 1234 assets | tail -3
assets/late.dat:12349
assets/late.dat:21234
assets/late.dat: WARNING: stopped searching binary file after match (found "\0" byte around offset 168894)
```

The warning on the last line means that `rg` found a NUL byte and stopped searching, so matches may remain after that point.

**A file whose name you pass directly is searched in binary mode even by default.** Unlike a file inside a directory, it is a search target that you specified explicitly. Instead of the matching lines, only the fact that there was a match is printed.

```console
$ rg alpha assets/blob.dat; echo "exit=$?"
binary file matches (found "\0" byte around offset 37)
exit=0
```

## `--binary`: find out that there was a match

`--binary` searches every file in binary mode. Even in a search that walks directories, you can tell whether a binary file had a match. The matching lines are not printed, so that the terminal is not messed up.

```console
$ rg --binary alpha assets; echo "exit=$?"
assets/blob.dat: binary file matches (found "\0" byte around offset 37)
exit=0
```

If binary mode reports no match, the file really has no match. The difference from the default is that the default stop only means nothing was found up to that point, and there may be a match in the rest.

## `-a`: search as text

`-a` (`--text`) turns off the binary check. Use it when you search a text file whose contents have a NUL byte, or when you look for a string inside a binary.

```console
$ rg -a alpha assets
assets/blob.dat
1:acme-record: alpha
```

The matching lines of a binary file can contain control characters that mess up the terminal. If necessary, look at the output of `-a` through `cat -v` or `less`. Using `-a` on a large binary file can also use a lot of memory.

## Memory maps change the decision

When the search targets are only a few files, `rg` reads the files with a memory map. With a memory map, the binary check is applied only to the first few KB of the file and to the matching lines. Otherwise, it is applied to every byte that is read. Even for the same file, whether it is regarded as binary changes with how it is searched.

```console
$ rg 1234 assets/late.dat | tail -2
12349
21234
$ rg --no-mmap 1234 assets/late.dat | tail -2
21234
binary file matches (found "\0" byte around offset 168894)
```

The first command read the file with a memory map, so it did not notice the NUL byte at the end and printed all the matches. The second used `--no-mmap` to avoid the memory map, so it noticed the NUL byte, stopped the search, and said so. If you want a stable decision, add `--no-mmap`. When you search just one large file, it can be slightly slower.

## Compressed files drop out as binary

Compressed files such as `.gz` and `.zst` contain NUL bytes, so they drop out as binary. Even with `-a`, they are searched in the compressed state, so nothing in their contents matches. To search the contents of compressed files, use `-z` ([`-z`: search compressed files](../preprocess/search-zip.md)).

# `-z`: search compressed files

You want to search access logs while they are still compressed. `rg` leaves compressed files out as binary, so nothing is found.

```console
$ rg favicon data; echo "exit=$?"
exit=1
```

With `-z` (`--search-zip`), `rg` runs the decompression command that matches the format of the file and searches the decompressed contents.

```console
$ rg -z favicon data
data/access.txt.bz2
2:127.0.0.1 - - [07/Dec/2026:10:00:05 +0900] "GET /favicon.ico HTTP/1.1" 404 9

data/access.txt.gz
2:127.0.0.1 - - [07/Dec/2026:10:00:05 +0900] "GET /favicon.ico HTTP/1.1" 404 9

data/access.txt.xz
2:127.0.0.1 - - [07/Dec/2026:10:00:05 +0900] "GET /favicon.ico HTTP/1.1" 404 9

data/access.txt.zst
2:127.0.0.1 - - [07/Dec/2026:10:00:05 +0900] "GET /favicon.ico HTTP/1.1" 404 9
```

## Supported formats

| Format | File names | Command used to decompress |
|---|---|---|
| gzip | `.gz`, `.tgz` | `gzip` |
| bzip2 | `.bz2`, `.tbz2` | `bzip2` |
| xz | `.xz`, `.txz` | `xz` |
| lzma | `.lzma` | `xz` |
| lz4 | `.lz4` | `lz4` |
| Brotli | `.br` | `brotli` |
| Zstandard | `.zst`, `.zstd` | `zstd` |
| compress | `.Z` | `uncompress` |

`rg` has no decompression code of its own, so these commands must be on `PATH`.

**For a format whose decompression command is not on `PATH`, there is no error: the file is handled without being decompressed.** As a result, the compressed file drops out as binary and nothing is found. To check this, set up an environment that has only `gzip`.

```console
$ PATH=$HOME/min rg -z -l api data
data/access.txt.gz
```

The `.gz` file was found, but the `.bz2`, `.xz`, and `.zst` files are not in the list.

## It identifies the format even when the extension is wrong

Even if the extension of the file name does not indicate the compression format, `rg` identifies the format from the first few bytes of the file (the magic number). Only formats without a magic number, such as lzma and Brotli, are identified by their extensions.

```console
$ cp data/access.txt.gz data/blob.bin
$ rg -z -c favicon data/blob.bin
1
```

## Archives are not searched

`-z` covers only formats that compress a single file. An archive that bundles several files, such as `.tar.gz`, becomes the `tar` format when it is decompressed. `tar` contains NUL bytes, so it is treated as binary, and the files inside are not searched.

```console
$ tar czf data/a.tar.gz src
$ rg -z 'def retry' data/a.tar.gz
binary file matches (found "\0" byte around offset 4)
```

## Performance

Decompression starts a command for each file. If there are many compressed files, the search takes time in proportion to the number of commands started. It is better not to add `-z` to everyday searches and to add it only when you search compressed files.

# Automatic filtering

While it walks directories, `rg` leaves out files that are thought not to be meant for people to read, without you specifying anything.

| Left out automatically | Option to bring it back |
|---|---|
| Files listed in ignore files such as `.gitignore` | `--no-ignore` |
| Hidden files and hidden directories (names that start with `.`) | `--hidden` (`-.`) |
| Binary files | `--binary`, `-a` |
| Targets of symbolic links | `-L` (`--follow`) |

There is also `-u`, which combines three of these options into one ([`-u`: remove the filters step by step](unrestricted.md)).

## Only files found while walking are left out

This filtering applies only to files found while walking a directory. A file whose name you pass directly is searched, even if it is listed in `.gitignore` or is a hidden file ([Where to search: files, directories, and standard input](../basics/paths.md)).

## Ignore files take effect inside a Git repository

The rules of `.gitignore` are used only when you search inside a Git repository, that is, a directory that has a `.git` directory. If there is a `.gitignore` in a place that is not a repository, `rg` does not read it.

```console
$ cd ../notes
$ rg TODO
memo.tmp
1:TODO delete this memo

todo.txt
2:write the handbook TODO
```

`notes` has a `.gitignore` that ignores `*.tmp`, but it is not a Git repository, so `memo.tmp` was searched too. To make `rg` follow `.gitignore` in a place that is not a repository, add `--no-require-git`.

```console
$ rg --no-require-git TODO
todo.txt
2:write the handbook TODO
$ cd ../acme
```

`.ignore` and `.rgignore` are read whether or not the place is a Git repository.

## Binary files drop out after they are opened

A binary file cannot be recognized at the stage of walking the directory. It drops out of the search at the moment `rg` opens the file and finds a NUL byte in its contents. So binary files also appear in the list from `--files`.

```console
$ rg --files assets
assets/blob.dat
assets/logo.png
$ rg SECRET assets
```

The first command printed both files in `assets`. The second prints nothing. The handling of binary files is explained in [`--binary` / `-a`: handle binary files](../encoding/binary.md).

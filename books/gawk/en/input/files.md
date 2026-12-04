# `BEGINFILE` / `ENDFILE`: run an action for each file

When you pass several files to `gawk`, it reads them one after another from the first to the last, as if they were a single input. When you want to do something at the boundary between files, or skip a file that cannot be read, use `BEGINFILE` and `ENDFILE`, which are unique to gawk.

## Running code before and after each file

`BEGINFILE` runs before the first record of each file is read. `ENDFILE` runs after the last record of that file has been read.

```console
$ gawk 'BEGINFILE { print "start", FILENAME } ENDFILE { print "end", FILENAME, FNR }' staff.txt members.tsv
start staff.txt
end staff.txt 5
start members.tsv
end members.tsv 5
```

While `NR` is the line number counted across all files, `FNR` restarts from 1 for each file. Inside `ENDFILE`, `FNR` is the number of lines in that file.

## Skipping a file that cannot be read

If you pass a file that does not exist, gawk stops with a fatal error. If you check `ERRNO` inside `BEGINFILE` and run `nextfile`, gawk skips that file and continues.

```console
$ gawk 'BEGINFILE { if (ERRNO) { print "skip", FILENAME ": " ERRNO; nextfile } } { n++ } END { print n, "lines" }' staff.txt nofile.txt members.tsv
skip nofile.txt: No such file or directory
10 lines
```

`ERRNO` holds a description of the most recent error as a string.

## `nextfile`: stop reading the rest of a file

`nextfile` moves on to the next file without reading the rest of the current one. It is handy when you want to look at only the first few lines of each file.

```console
$ gawk 'FNR == 1 { print FILENAME } FNR == 2 { nextfile }' staff.txt members.tsv
staff.txt
members.tsv
```

# `-M` / `-m` / `--trim` / `--stats`: limit the amount of output

When there are too many results, or the lines are too long, there are options that limit the amount of output.

## `-M`: omit long lines

`-M` (`--max-columns`) does not print lines longer than the given length. The unit of length is bytes, not characters. `vendor/lib.js` has one very long line.

```console
$ rg -M 60 acme vendor/lib.js
1:[Omitted long line with 1 matches]
```

Instead of the line itself, a message saying that it was omitted was printed. With `--max-columns-preview`, `rg` shows the beginning of the line and the number of matches in the rest.

```console
$ rg -M 60 --max-columns-preview acme vendor/lib.js
1:!function(){var _=function(a){return a+1};var _=function(a){ [... 1 more match]
```

`-M 0` removes the limit on length. Use it when you made `-M` a default in the configuration file and want to remove it just once.

## `-m`: limit the count per file

`-m` (`--max-count`) limits the number of matching lines printed from one file.

```console
$ rg -m 1 -n def src/acme/config.py src/acme/utils.py
src/acme/utils.py
4:def format_duration(seconds):

src/acme/config.py
7:def load_config(path=DEFAULT_PATH):
```

It is a limit per file, not a total across all the files.

## `--max-bytes`: limit the bytes read

`--max-bytes` limits the number of bytes read from one file. When you know the match is in a header at the start of the file, it saves you from reading a large file to the end.

```console
$ rg --max-bytes 100 def src/acme/utils.py
4:def format_duration(seconds):
```

## `--trim`: omit leading whitespace

`--trim` removes the whitespace (indentation) at the start of the lines it prints.

```console
$ rg --trim TODO src/acme/config.py
8:# TODO: support the ACME_CONFIG environment variable
```

## `--stats`: print search statistics

`--stats` prints, after the results, the number of matching lines and parts, the number of files searched, the time taken, and so on. The times change from run to run.

```console
$ rg --stats TODO src
src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM


2 matches
2 matched lines
2 files contained matches
5 files searched
144 bytes printed
2458 bytes searched
0.000032 seconds spent searching
0.002254 seconds total
```

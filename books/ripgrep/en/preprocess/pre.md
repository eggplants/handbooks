# `--pre` / `--pre-glob`: preprocess files with any command

Specifications are distributed as PDFs. You want to search them with `rg`, but you cannot search a PDF even with `-a`.

```console
$ rg -a timeout docs/spec.pdf; echo "exit=$?"
exit=1
```

This is because the body text of a PDF is compressed, or its characters are laid out apart from each other. If you turn the PDF into text with a command called `pdftotext` and then search, you find it.

```console
$ pdftotext docs/spec.pdf - | rg timeout
The default timeout is 30 seconds.
```

Converting file by file is tedious, so leave the conversion command to `rg` with `--pre`.

## `--pre`: specify the conversion command

Pass exactly one command to `--pre`. For each file to be searched, `rg` runs that command. It passes the path of the file as the first and only argument and the contents of the file on standard input, and it searches what the command writes to standard output.

Write a shell script that fits `pdftotext` to this convention.

```console
$ printf '#!/bin/sh\nexec pdftotext - -\n' > pre.sh
$ chmod +x pre.sh
$ cat pre.sh
#!/bin/sh
exec pdftotext - -
$ rg --pre ./pre.sh Commentz docs/spec.pdf
4:The Commentz-Walter algorithm is not used here.
```

Put `pre.sh` in a directory on your `PATH`, or pass it with a path, as in `./pre.sh`.

## It fails on files it cannot convert

`--pre` applies to every file that is searched. If you pass a file that is not a PDF to `pdftotext`, the conversion fails and causes an error.

```console
$ rg --pre ./pre.sh -c timeout docs/architecture.md
rg: docs/architecture.md: preprocessor command failed: '"./pre.sh" "docs/architecture.md"': 
-------------------------------------------------------------------------------
Syntax Warning: May not be a PDF file (continuing anyway)
Syntax Error: Couldn't find trailer dictionary
Syntax Error: Couldn't find trailer dictionary
Syntax Error: Couldn't read xref table
-------------------------------------------------------------------------------
```

## `--pre-glob`: limit the files to convert

If you pass a glob to `--pre-glob`, the conversion command runs only for the files that match the glob. Other files are searched as they are.

```console
$ rg --pre ./pre.sh --pre-glob '*.pdf' -c timeout docs
docs/architecture.md:1
docs/spec.pdf:1
```

Only the PDF was converted, and the Markdown file was searched without conversion. The conversion command is started fewer times, so when there are many files, the search is faster too.

## Change the conversion by file type

A single script can also branch by the type of the file. The script receives the path of the file as its first argument.

```sh
#!/bin/sh
# pre.sh: pass PDFs through pdftotext and print everything else as it is

case "$1" in
*.pdf)
  # pdftotext fails on an empty file, so check for that first
  if [ -s "$1" ]; then
    exec pdftotext - -
  else
    exec cat
  fi
  ;;
*)
  exec cat
  ;;
esac
```

## Use it for encoding conversion

`--pre` can be used not only for special formats such as PDF but also for encoding conversion. A Shift_JIS file can be searched with `-E shift_jis` ([`-E`: search encodings other than UTF-8](../encoding/encoding.md)), but you can also pass a script that converts it to UTF-8 with `iconv`.

```console
$ printf '#!/bin/sh\niconv -f SHIFT_JIS -t UTF-8\n' > sjis.sh
$ chmod +x sjis.sh
$ rg --pre ./sjis.sh --pre-glob 'sjis*' 'タイムアウト' legacy
legacy/sjis.txt
2:タイムアウトは30秒
```

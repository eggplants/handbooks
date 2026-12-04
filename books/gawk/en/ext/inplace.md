# `-i inplace`: edit files in place

You want to rewrite values in a configuration file in one go. awk only writes its result to standard output and does not modify the original file. To replace the original file, as `sed -i` does, use the bundled `inplace` extension.

## Rewriting a file

With `-i inplace` (`--include inplace`), the output of `print` is written to the file that is currently being read.

```console
$ gawk -i inplace '{ sub(/dev/, "development") } 1' members.tsv
$ cat members.tsv
name	dept	age
alice	development	31
bob	ops	45
carol	development	28
dave	sales	39
```

Because `1` is always true and the action is omitted, `print` runs. Only the lines you `print` remain in the file, so to drop a line, do not run `print` for it.

## `inplace::suffix`: keep a backup

If you give the variable `inplace::suffix` a suffix, the original file is kept under that name.

```console
$ gawk -i inplace -v inplace::suffix=.bak '{ print NR ": " $0 }' staff.txt
$ ls staff*
staff.txt
staff.txt.bak
$ head -2 staff.txt staff.txt.bak
==> staff.txt <==
1: alice 4.00 10
2: bob 3.75 0

==> staff.txt.bak <==
alice 4.00 10
bob 3.75 0
```

## Adding a line at the top of a file with `BEGINFILE`

A `print` inside `BEGINFILE` is also written to the file, so you can add a heading at the top.

```console
$ gawk -i inplace 'BEGINFILE { print "# processed" } { print }' dup.txt
$ head -3 dup.txt
# processed
apple
banana
```

## Caution: check the result before you run it

`-i inplace` rewrites the original file. If a mistake in the program corrupts the contents, you cannot restore them. First run the program without `-i inplace` and check the output, or keep a backup with `inplace::suffix`.

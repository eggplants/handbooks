# `uniq` / `comm` / `join`: duplicates and matching

```console
$ uniq dup.txt
a
b
c
$ uniq -c dup.txt
      2 a
      1 b
      3 c
$ uniq -d dup.txt
a
c
$ uniq -u dup.txt
b
$ printf 'b\na\nb\n' | uniq
b
a
b
$ printf 'b\na\nb\n' | sort | uniq
a
b
```

`uniq` collapses identical lines that are **adjacent** into one. Identical lines that are far apart are treated as different, so combine it with `sort`. `-c` prints the count, `-d` prints only lines that were duplicated, and `-u` prints only lines that were not. `-i` ignores case, `-f N` skips the first N fields, and `-s N` skips the first N characters when comparing.

## `comm`: compare two sorted files

```console
$ comm s1.txt s2.txt
a
		b
		c
d
	e
$ comm -12 s1.txt s2.txt
b
c
$ comm -23 s1.txt s2.txt
a
d
$ comm -13 s1.txt s2.txt
e
```

`comm` prints the lines found only in s1 in column 1, the lines found only in s2 in column 2, and the lines found in both in column 3. `-1`, `-2`, and `-3` suppress the respective columns. `-12` leaves only the common lines, and `-23` leaves the lines found only in s1.

## `join`: join files on a field

```console
$ join names.txt places.txt
1 alice tokyo
3 carol kyoto
$ join -a1 names.txt places.txt
1 alice tokyo
2 bob
3 carol kyoto
$ join -v1 names.txt places.txt
2 bob
$ join -a1 -e '-' -o 1.1,1.2,2.2 names.txt places.txt
1 alice tokyo
2 bob -
3 carol kyoto
```

`join` combines the lines of two files whose first field (the join field) is equal. By default, it prints only the lines that appear in both. `-a1` also prints the lines of the first file that have no match in the second, and `-v1` prints only those lines. `-e` gives the string that fills in missing fields, and `-o` specifies which fields to print. Change the join field with `-1 N` and `-2 N`.

## In uutils

The examples listed here produce the same output in uutils as in GNU.

```console
$ uniq -c dup.txt
      2 a
      1 b
      3 c
$ comm -12 s1.txt s2.txt
b
c
$ join -a1 -e '-' -o 1.1,1.2,2.2 names.txt places.txt
1 alice tokyo
2 bob -
3 carol kyoto
```

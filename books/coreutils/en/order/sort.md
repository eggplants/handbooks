# `sort`: sort lines

```console
$ sort fruits.txt
apple
apple
banana
cherry
$ sort -r fruits.txt
cherry
banana
apple
apple
$ sort -u fruits.txt
apple
banana
cherry
$ sort nums.txt
1
10
100
9
$ sort -n nums.txt
1
9
10
100
$ sort -nr nums.txt
100
10
9
1
```

By default, `sort` compares lines as strings. That is why `10` comes before `9`; add `-n` when you want to compare them as numbers. `-u` removes duplicates after sorting, leaving one copy of each line.

## Comparing human-readable sizes and version numbers

```console
$ sort -h sizes.txt
512
2K
1M
3G
$ sort ver.txt
v1.10
v1.2
v1.9
$ sort -V ver.txt
v1.2
v1.9
v1.10
$ sort -M mon.txt
Jan
Feb
Mar
```

`-h` treats `K`, `M`, and `G` as units. It is often used as `du -h | sort -h`. `-V` compares version numbers (`1.10` comes after `1.2`), and `-M` compares month names.

## `-k`: sort by field

```console
$ sort -k2n people.txt
bob 25 osaka
alice 30 tokyo
carol 35 kyoto
bob 40 nagoya
$ sort -k1,1 -k2,2nr people.txt
alice 30 tokyo
bob 40 nagoya
bob 25 osaka
carol 35 kyoto
$ printf 'b:2\na:10\nc:1\n' | sort -t: -k2n
c:1
b:2
a:10
```

`-k N` compares from the Nth field to the end of the line, and `-k N,N` compares only the Nth field. The `n` and `r` that follow apply to that field only. Fields are separated by blanks by default, and `-t` changes the separator. The second example sorts by field 1 and, when those are equal, by field 2 in descending order.

**Writing just `-k2` compares everything from field 2 to the end of the line as one string.** When lines have leading blanks, or when you want to compare only a single field, write `-k2,2`.

## Other options

| Option | Description |
|---|---|
| `-s` | Keep lines that compare equal in their input order (stable sort) |
| `-c` | Only check whether the input is sorted. Exit status 1 if it is not |
| `-m` | Merge several already-sorted files without sorting them again |
| `-o FILE` | Write the output to FILE. Safe even when FILE is the input file |
| `-R` | Sort in random order |
| `-z` | Use NUL as the line delimiter |
| `--debug` | Annotate which fields were compared and how |
| `-S SIZE`, `-T DIR`, `--parallel=N` | Memory size, location of temporary files, number of parallel threads |

```console
$ sort -c fruits.txt; echo $?
sort: fruits.txt:2: disorder: apple
1
$ sort -o fruits.txt fruits.txt; cat fruits.txt
apple
apple
banana
cherry
$ sort -k2n --debug people.txt | head -n 6
sort: text ordering performed using ‘C.UTF-8’ sorting rules
sort: key 1 is numeric and spans multiple fields
sort: numbers use ‘.’ as a decimal point in this locale
bob 25 osaka
    __
____________
alice 30 tokyo
      __
______________
```

Unlike `sort f > f`, which redirects standard output, `sort -o` writes only after it has finished reading, so you can name the same file.

## In uutils

Sorting by number and by unit gives the same results. The only differences in the `--debug` output are the name of the collation rules on the first line (`C.UTF-8` for GNU, `und.UTF-8` for uutils) and the shape of the quotation marks in the messages (`‘’` versus `''`). The difference in ordering when you set a locale was covered in [Locale and collation order](../common/locale.md).

```console
$ sort -k2n --debug people.txt | head -n 4
sort: text ordering performed using ‘C.UTF-8’ sorting rules
sort: key 1 is numeric and spans multiple fields
sort: numbers use ‘.’ as a decimal point in this locale
bob 25 osaka
    __
____________
alice 30 tokyo
$ sort -k2n --debug people.txt | head -n 4
sort: text ordering performed using ‘und.UTF-8’ sorting rules
sort: key 1 is numeric and spans multiple fields
sort: numbers use '.' as a decimal point in this locale
bob 25 osaka
    __
____________
alice 30 tokyo
$ sort -h sizes.txt
512
2K
1M
3G
$ sort -V ver.txt
v1.2
v1.9
v1.10
$ sort -k1,1 -k2,2nr people.txt
alice 30 tokyo
bob 40 nagoya
bob 25 osaka
carol 35 kyoto
```

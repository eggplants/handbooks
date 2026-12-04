# Removing duplicates, transposing, and matching two files

These are jobs that come up again and again when you reshape text, collected as one-liners.

## Removing duplicate lines

Keep only the first occurrence of each line, without sorting.

```console
$ gawk '!seen[$0]++' dup.txt
apple
banana
cherry
```

To judge duplicates by one column only, use that column as the key.

```console
$ gawk '!seen[$1]++' staff.txt
alice 4.00 10
bob 3.75 0
carol 4.50 22
dave 4.00 0
erin 5.00 12
```

## Transposing rows and columns

```console
$ cat matrix.txt
1 2 3
4 5 6
$ gawk '{ for (i = 1; i <= NF; i++) m[NR, i] = $i; if (NF > nf) nf = NF } END { for (i = 1; i <= nf; i++) { s = ""; for (j = 1; j <= NR; j++) s = s (j > 1 ? " " : "") m[j, i]; print s } }' matrix.txt
1 4
2 5
3 6
```

## Matching two files: `NR == FNR`

Keep the first file in an array and compare it with the lines of the second file. When you pass two files, `NR` and `FNR` are equal only while the first file is being read.

```console
$ printf 'alice 100\ncarol 250\n' > bonus.txt
$ gawk 'NR == FNR { bonus[$1] = $2; next } $1 in bonus { print $1, $2, bonus[$1] }' bonus.txt staff.txt
alice 4.00 100
carol 4.50 250
```

`$1 in bonus` checks whether the name in `staff.txt` appears in `bonus.txt`. Lines whose names do not appear are not printed.

## Removing empty lines, and leading and trailing whitespace

```console
$ printf 'a\n\n  b  \n\nc\n' | gawk 'NF'
a
  b  
c
$ printf '  b  \n' | gawk '{ gsub(/^[ \t]+|[ \t]+$/, ""); print "[" $0 "]" }'
[b]
```

A line where `NF` is 0 is false, so the pattern `NF` alone removes empty lines.

## Word frequency

```console
$ cat words.txt
the quick brown fox
jumps over the lazy dog
the end
$ gawk '{ for (i = 1; i <= NF; i++) w[tolower($i)]++ } END { PROCINFO["sorted_in"] = "@val_num_desc"; for (k in w) print w[k], k }' words.txt | head -1
3 the
```

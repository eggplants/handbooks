# Associative arrays: `in` and `delete`

To count the requests for each IP address in the access log, prepare an array keyed by IP address and increment the matching element on each line.

```console
$ gawk '{ count[$1]++ } END { for (ip in count) print ip, count[ip] }' access.log | sort
192.0.2.10 3
192.0.2.11 2
192.0.2.12 1
198.51.100.7 2
```

`count[$1]++` creates the element if it does not exist yet, treats it as 0, and adds 1. `for (key in array)` visits every key of the array, one at a time.

**The order in which `for (key in array)` visits the keys is not guaranteed.** It can change with the order in which the elements were added, or with the gawk version. When the order matters, pass the output to `sort` or use `PROCINFO["sorted_in"]`, described on the next page.

## Testing whether an element exists: `in`

`(key in array)` returns true or false depending on whether an element with that key exists. It does not create an element.

Writing just `array[key]`, on the other hand, creates an empty element if none exists. If you refer to an element to check for its existence, the array grows.

```console
$ gawk 'BEGIN { if ("x" in a) print "yes"; else print "no"; print length(a); if (a["x"] == "") print "empty"; print length(a), ("x" in a) }'
no
0
empty
1 1
```

## Deleting elements: `delete`

`delete array[key]` removes one element. `delete array` removes all elements. `length(array)` counts the elements.

```console
$ gawk 'BEGIN { a[1]; a[2]; delete a[1]; print length(a); delete a; print length(a) }'
1
0
```

## Removing duplicates

If you use the line as the key and remember whether you have already seen it, you can remove duplicates while keeping the order.

```console
$ gawk '!seen[$0]++' dup.txt
apple
banana
cherry
```

`seen[$0]++` returns the value from before the increment. A line seen for the first time gives 0 (false), so `!` makes it true and the line is printed. From the second time on, the value is 1 or more (true), so the line is not printed.

## Multiple subscripts: `SUBSEP`

You can use several subscripts by separating them with commas. Internally, they are treated as a single string in which the subscripts are joined with `SUBSEP` (a control character by default). To get them back, split the key with `split()`.

```console
$ gawk 'BEGIN { a["east", "pen"] = 3; for (k in a) { split(k, p, SUBSEP); print p[1], p[2], a[k] }; print (("east", "pen") in a) }'
east pen 3
1
```

This example summarizes `sales.csv` by each pair of region and item.

```console
$ gawk -F, 'NR > 1 { qty[$2, $3] += $4 } END { for (k in qty) { split(k, p, SUBSEP); print p[1], p[2], qty[k] } }' sales.csv | sort
east note 3
east pen 12
west ink 1
west note 7
west pen 5
```

## Creating an array from a string: `split()`

`split(string, array, separator)` splits a string at the separator, puts the pieces into the array, and returns the number of elements. The subscripts of the array start at 1.

```console
$ gawk 'BEGIN { n = split("2026-12-04", d, "-"); print n, d[1], d[2], d[3] }'
3 2026 12 04
```

If you omit the separator, `FS` is used. If you pass an empty string `""` as the separator, the string is split into single characters.

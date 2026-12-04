# `PROCINFO["sorted_in"]` / `asort` / `asorti`: sort

You want a ranking in descending order of count. Looping over an array with `for (k in a)` alone does not fix the order. gawk has a way to specify the order of the loop, and functions that sort the array itself.

## `PROCINFO["sorted_in"]`: set the loop order

If you assign a sort order to `PROCINFO["sorted_in"]` before `for (k in a)`, the loop runs in that order.

```console
$ gawk 'BEGIN { PROCINFO["sorted_in"] = "@ind_str_asc"; n = split("pear apple fig", w); for (i = 1; i <= n; i++) c[w[i]] = length(w[i]); for (k in c) print k, c[k] }'
apple 5
fig 3
pear 4
$ gawk 'BEGIN { PROCINFO["sorted_in"] = "@val_num_desc"; c["a"] = 3; c["b"] = 10; c["c"] = 7; for (k in c) print k, c[k] }'
b 10
c 7
a 3
```

The main values you can specify are the following.

| Value | Order |
|---|---|
| `@ind_str_asc`, `@ind_str_desc` | Keys as strings, ascending, descending |
| `@ind_num_asc`, `@ind_num_desc` | Keys as numbers, ascending, descending |
| `@val_str_asc`, `@val_str_desc` | Values as strings, ascending, descending |
| `@val_num_asc`, `@val_num_desc` | Values as numbers, ascending, descending |
| `@unsorted` | No sorting (default) |

## Writing your own comparison function

To define the order yourself, assign the name of a function to `PROCINFO["sorted_in"]`. The function receives the keys and values of two elements (`i1, v1, i2, v2`). It returns a negative number to put the first element before the second, a positive number to put it after, and 0 if they are equal.

```console
$ gawk 'function byLen(i1, v1, i2, v2) { return length(v1) - length(v2) } BEGIN { a[1] = "ccc"; a[2] = "a"; a[3] = "bb"; PROCINFO["sorted_in"] = "byLen"; for (i in a) print a[i] }'
a
bb
ccc
```

## Printing in descending order of count

This example lists the count for each IP address in descending order.

```console
$ gawk '{ count[$1]++ } END { PROCINFO["sorted_in"] = "@val_num_desc"; for (ip in count) print count[ip], ip }' access.log
3 192.0.2.10
2 198.51.100.7
2 192.0.2.11
1 192.0.2.12
```

The order of entries with the same count is not defined. To define it, compare a second key in the comparison function.

## `asort()` / `asorti()`: sort an array

`asort(array)` sorts the values of an array in ascending order and renumbers the subscripts from 1. `asorti(array, destination)` sorts the keys and stores them in the destination array. Both return the number of elements.

```console
$ gawk 'BEGIN { n = split("c a b", x); asort(x); for (i = 1; i <= n; i++) printf "%s ", x[i]; print ""; y["z"] = 1; y["m"] = 2; m = asorti(y, z); for (i = 1; i <= m; i++) printf "%s ", z[i]; print "" }'
a b c 
m z 
```

`asort(array)` modifies the original array. To keep the original, use the form `asort(source, result)`, which puts the sorted values in another array.

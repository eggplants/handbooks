# Arrays of arrays

You want to keep sales by item for each region. In `a["east", "pen"]` from the previous page, the keys are merged into a single string. gawk also has "arrays of arrays," in which an element of an array is itself an array.

```console
$ gawk -F, 'NR > 1 { qty[$2][$3] += $4 } END { for (r in qty) for (i in qty[r]) print r, i, qty[r][i] }' sales.csv | sort
east note 3
east pen 12
west ink 1
west note 7
west pen 5
```

`qty[$2][$3]` stacks subscripts, each in its own `[ ]`. `qty[r]` is an array, so `for (i in qty[r])` loops over the inner array.

## Difference from `SUBSEP`

| Syntax | How the key is handled | How to get the parts |
|---|---|---|
| `a[x, y]` | A single string that joins `x` and `y` with `SUBSEP` | Split with `split(k, p, SUBSEP)` |
| `a[x][y]` | `a[x]` is an array, and `y` is a key in it | `for (j in a[x])` |

Arrays of arrays are easier to work with when you loop over only the inside of `a[x]` or count its elements (`length(a[x])`).

## Testing whether something is an array: `isarray()` and `typeof()`

You can check whether an element is an array or a value with `isarray()` or `typeof()`.

```console
$ gawk 'BEGIN { a["x"][1] = "p"; a["x"][2] = "q"; print isarray(a["x"]), length(a["x"]); print typeof(x), typeof(1), typeof("s"), typeof(a) }'
1 2
untyped number string array
```

**A variable you have used as a scalar cannot be used as an array.** The reverse is also true, and gawk stops with a fatal error.

```console
$ gawk 'BEGIN { a = 1; a[1] = 2 }'
gawk: cmd. line:1: fatal: attempt to use scalar `a' as an array
```

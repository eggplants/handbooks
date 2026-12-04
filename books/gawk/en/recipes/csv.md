# Summarizing a CSV file

From `sales.csv`, you want to find the sales for each region and the quantity for each item.

```console
$ cat sales.csv
date,region,item,qty,price
2026-11-01,east,pen,10,120
2026-11-01,west,pen,5,120
2026-11-02,east,note,3,300
2026-11-03,west,note,7,300
2026-11-03,east,pen,2,120
2026-11-04,west,ink,1,800
```

## Sales per region

Multiply the quantity by the unit price and add the results for each region. The first line is the header, so skip it with `NR > 1`.

```console
$ gawk --csv 'NR > 1 { sales[$2] += $4 * $5 } END { for (r in sales) print r, sales[r] }' sales.csv | sort
east 2340
west 3500
```

## Selecting columns by header name

So that you do not have to remember column positions, read the header line and build an array that looks up the column number from the name.

```console
$ gawk --csv '
  NR == 1 { for (i = 1; i <= NF; i++) col[$i] = i; next }
  { total[$col["item"]] += $col["qty"] }
  END { for (k in total) print k, total[k] }
' sales.csv | sort
ink 1
note 10
pen 17
```

`$col["item"]` is the third field, because `col["item"]` has the value 3 and that value is used as the field number.

## Cross-tabulating regions and items

```console
$ gawk --csv 'NR > 1 { qty[$2][$3] += $4 } END { for (r in qty) for (i in qty[r]) print r, i, qty[r][i] }' sales.csv | sort
east note 3
east pen 12
west ink 1
west note 7
west pen 5
```

## Printing with a heading

To print a formatted report, print the heading in `BEGIN` and the total in `END`.

```console
$ gawk --csv '
  BEGIN { printf "%-6s %6s\n", "item", "sales" }
  NR > 1 { s[$3] += $4 * $5; all += $4 * $5 }
  END { PROCINFO["sorted_in"] = "@ind_str_asc"; for (k in s) printf "%-6s %6d\n", k, s[k]; printf "%-6s %6d\n", "total", all }
' sales.csv
item    sales
ink       800
note     3000
pen      2040
total    5840
```

## Printing CSV

`--csv` changes only how input is read. You build the output yourself, separating fields with `OFS`. When a value contains a comma or a quotation mark, enclose it in `"` and turn each `"` inside it into `""`.

```console
$ gawk --csv -v OFS=, '{ for (i = 1; i <= NF; i++) if ($i ~ /[,"]/) { gsub(/"/, "\"\"", $i); $i = "\"" $i "\"" } print }' quoted.csv
name,note,score
alice,"likes tea, not coffee",80
bob,"said ""hello"" twice",65
carol,plain,92
```

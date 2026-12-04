# CSV を集計する

`sales.csv` から、地域ごとの売上と、品目ごとの数量を求めたい。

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

## 地域ごとの売上

数量と単価を掛けて、地域ごとに足す。1 行目は見出しなので、`NR > 1` で飛ばす。

```console
$ gawk --csv 'NR > 1 { sales[$2] += $4 * $5 } END { for (r in sales) print r, sales[r] }' sales.csv | sort
east 2340
west 3500
```

## 見出しの名前で列を選ぶ

列の位置を覚えなくてよいように、見出し行を読んで、名前から列番号を引く配列を作る。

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

`$col["item"]` は、`col["item"]` の値（3）を番号とした、3 列目のフィールドである。

## 地域と品目のクロス集計

```console
$ gawk --csv 'NR > 1 { qty[$2][$3] += $4 } END { for (r in qty) for (i in qty[r]) print r, i, qty[r][i] }' sales.csv | sort
east note 3
east pen 12
west ink 1
west note 7
west pen 5
```

## 見出しを付けて出力する

整形して出すときは、`BEGIN` で見出しを出し、`END` で合計を出す。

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

## CSV で出力する

`--csv` は、入力の読み方だけを変える。出力は `OFS` で区切って自分で組み立てる。値にカンマや引用符を含むときは、`"` でくくり、中の `"` を `""` に直す。

```console
$ gawk --csv -v OFS=, '{ for (i = 1; i <= NF; i++) if ($i ~ /[,"]/) { gsub(/"/, "\"\"", $i); $i = "\"" $i "\"" } print }' quoted.csv
name,note,score
alice,"likes tea, not coffee",80
bob,"said ""hello"" twice",65
carol,plain,92
```

# ほかのコマンドと組み合わせる

gawk はパイプの途中にも使える。ほかのコマンドの出力を整えたり、gawk の出力を別のコマンドに渡したりする。

## `jq` と組み合わせる

JSON を gawk で直接読むのは難しい。`jq` で TSV に変えてから、gawk で集計する。`jq` は JSON を整形して取り出すコマンドで、`@tsv` はタブ区切りの行を作る。

```console
$ cat > scores.json <<'EOF'
[{"name":"alice","score":80},{"name":"bob","score":65},{"name":"carol","score":92}]
EOF
$ jq -r '.[] | [.name, .score] | @tsv' scores.json | gawk -F'\t' '{ sum += $2; if ($2 > max) { max = $2; who = $1 } } END { print "avg", sum / NR, "max", who }'
avg 79 max carol
```

## `sort` と組み合わせる

gawk は並べ替えに `PROCINFO["sorted_in"]` を持つが、列を指定して整数順に並べるような処理は、`sort` に渡すほうが短い。出力の先頭に見出しを付けて、残りだけを `sort` に渡すこともできる。

```console
$ gawk -F, 'NR > 1 { s[$2] += $4 * $5 } END { for (r in s) print s[r], r }' sales.csv | sort -rn
3500 west
2340 east
```

見出しを付けたまま並べ替えるときは、`gawk` の中で `sort` を呼ぶ。

```console
$ gawk -F, 'BEGIN { print "total region" } NR > 1 { s[$2] += $4 * $5 } END { for (r in s) print s[r], r | "sort -rn" }' sales.csv
total region
3500 west
2340 east
```

## `xargs` に渡す

条件で選んだ行から、コマンドの引数を作って渡す。

```console
$ gawk '$3 == 0 { print $1 }' staff.txt | xargs -n 1 echo "no overtime:"
no overtime: bob
no overtime: dave
```

## シェルの変数を渡す

シェルの変数は `-v` で gawk に渡す。シングルクォートの中に直接展開しない。

```console
$ limit=4.2; gawk -v limit="$limit" '$2 >= limit { print $1 }' staff.txt
carol
erin
```

プログラムの中にシェルの変数を直接埋め込むと、値に引用符が入ったときに、プログラムが壊れる。`-v` なら、値は変数として渡されるだけで、プログラムの一部にならない。

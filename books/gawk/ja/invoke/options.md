# `-f` / `-v` / `-F`: プログラムと変数と区切りを渡す

集計の条件を毎回シェルの履歴から探すのをやめて、プログラムをファイルにしたい。変数の値はプログラムを書き換えずに外から変えたい。そのためのオプションが `-f`、`-v`、`-F` である。

| オプション | 内容 |
|---|---|
| `-f ファイル`、`--file=ファイル` | プログラムをファイルから読む。何度でも指定できる |
| `-e 'プログラム'`、`--source='プログラム'` | プログラムを引数で渡す。`-f` と組み合わせられる |
| `-v 変数=値`、`--assign=変数=値` | `BEGIN` の前に変数へ値を代入する |
| `-F 区切り`、`--field-separator=区切り` | フィールドの区切り（`FS`）を決める |
| `--` | これ以降をオプションとして読まない |

## `-f`: プログラムをファイルから読む

プログラムを `report.awk` に書き、`-f` で渡す。ファイルにはシングルクォートもエスケープも要らない。

```console
$ cat > report.awk <<'EOF'
# 残業代の合計を求める
$3 > 0 { n++; total += $3 * $2 * 1.25 }
END { print n, total }
EOF
$ gawk -f report.awk staff.txt
3 248.75
```

`-f` は何度でも指定できて、ファイルは指定した順に連結される。関数の定義を別のファイルに分けるときに使う。

```console
$ cat > lib.awk <<'EOF'
function double(x) { return x * 2 }
EOF
$ cat > main.awk <<'EOF'
BEGIN { print double(21) }
EOF
$ gawk -f lib.awk -f main.awk
42
```

ファイル名にスラッシュを含まない場合、gawk は環境変数 `AWKPATH` に並んだディレクトリを順に探す。既定の `AWKPATH` にはカレントディレクトリと、gawk が標準で同梱する `awk` ライブラリのディレクトリが入っている。`-e` は、短いプログラムを `-f` のファイルと混ぜるのに使う。

```console
$ gawk -f lib.awk -e 'BEGIN { print double(4) }'
8
```

## `-v`: 変数を渡す

`-v` で渡した変数は `BEGIN` のアクションより前に代入されている。しきい値や区切りをプログラムの外から変えたいときに使う。

```console
$ gawk -v min=4.2 '$2 >= min { print $1 }' staff.txt
carol
erin
```

値のバックスラッシュは、gawk がエスケープシーケンスとして解釈する。`-v 'sep=\t'` と書けば、タブ文字が入る。

```console
$ gawk -v 'x=a\tb' 'BEGIN { print x }'
a	b
```

## ファイルの位置に書く `変数=値`

ファイルを渡す位置に `変数=値` と書くと、その位置のファイルを読み始める前に代入される。同じファイルでも、読むたびに別の値を使える。

```console
$ gawk '{ print x, $1 }' x=1 staff.txt x=2 members.tsv | sed -n '1p;6p'
1 alice
2 name
```

`-v` が `BEGIN` より前の代入であるのに対し、この形はその位置のファイルに到達するまで代入されない。そのため、`BEGIN` の中では見えない。

## `-F`: フィールドの区切りを変える

`-F` は、組み込み変数 `FS` を設定する。区切りが 1 文字なら、その文字そのものを区切りとして扱う。2 文字以上なら、正規表現として扱う。

```console
$ gawk -F, 'NR > 1 { print $2 }' sales.csv | head -2
east
west
$ gawk -F'[ ,]+' '{ print $2 }' <<< 'a, b  c'
b
```

**`-F` に `t` だけを渡しても、タブにはならない**。gawk は、`-Ft` を文字 `t` が区切りだと読む。タブで区切るには、`-F'\t'` と書く。

```console
$ printf 'a\tb c\n' | gawk -Ft '{ print $2 }'

$ printf 'a\tb c\n' | gawk -F'\t' '{ print $2 }'
b c
```

区切りに `|` や `.` のような正規表現の特殊文字を使う場合も、1 文字ならそのまま区切りになる。

```console
$ gawk -F'|' '{ print $2 }' <<< 'a|b|c'
b
$ gawk -F. '{ print $2 }' <<< 'a.b.c'
b
```

## `--`: オプションの終わり

プログラムをコマンドラインに直接書いたときは、プログラムのあとの `-n` のような引数は、そのままプログラムに渡される。`-f` でプログラムをファイルから渡したときは、`-n` が gawk 自身のオプション（`--non-decimal-data`）として読まれて、`ARGV` に入らない。`-` で始まる引数をプログラムに渡すには、`--` の後ろに書く。`--` は、gawk のオプションの終わりを示す。

```console
$ cat > args.awk <<'EOF'
BEGIN { for (i = 1; i < ARGC; i++) print i, ARGV[i] }
EOF
$ gawk -f args.awk -n foo
1 foo
$ gawk -f args.awk -- -n foo
1 -n
2 foo
```

シバンを使ったスクリプトでも、同じ理由で `-n` が取られる。[「シバンと `ARGV`: スクリプトにして引数を受け取る」](script.md)で、その対処を説明する。

## 注意: 存在しないファイルは、途中で止まる

読むファイルが存在しないと、gawk は致命的エラーで止まり、終了ステータスは 2 になる。ファイルの有無を確かめながら進めたいときは、[「`BEGINFILE` / `ENDFILE`: ファイルごとの処理」](../input/files.md)で説明する `BEGINFILE` を使う。

```console
$ gawk '{ print }' nofile.txt; echo "終了ステータス: $?"
gawk: fatal: cannot open file `nofile.txt' for reading: No such file or directory
終了ステータス: 2
```

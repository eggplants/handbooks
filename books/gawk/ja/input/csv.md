# `--csv` / `FPAT` / `FIELDWIDTHS`: CSV と固定幅を読む

`quoted.csv` の 2 列目には、カンマや引用符を含むものがある。`-F,` で分けると、引用符の中のカンマでも列が増えてしまう。CSV を正しく読むなら `--csv` を使う。

```console
$ cat quoted.csv
name,note,score
alice,"likes tea, not coffee",80
bob,"said ""hello"" twice",65
carol,plain,92
$ gawk -F, '{ print NF }' quoted.csv
3
4
3
3
$ gawk --csv '{ print NF }' quoted.csv
3
3
3
3
```

## `--csv`: CSV を読む

`--csv`（短い形は `-k`）を付けると、gawk は CSV の規則でレコードとフィールドを分ける。引用符でくくった中のカンマや改行は、フィールドの一部になる。くくった引用符は取り除かれ、中の `""` は `"` に戻る。

```console
$ gawk --csv '{ print $2 }' quoted.csv
note
likes tea, not coffee
said "hello" twice
plain
$ printf 'a,"b\nc",d\ne,f,g\n' | gawk --csv '{ print NR ": " NF }'
1: 3
2: 3
```

2 つ目の例では、引用符の中に改行を含む `b` と `c` が一つのフィールドになるので、レコードは 2 件で、どちらも 3 フィールドになる。

`--csv` のあいだは、レコードとフィールドの分け方が CSV の規則で決まり、`RS` と `FS` の値は使われない。`FS` や `FPAT` に代入すると、効果がないという警告が出る。

```console
$ echo 'a;b' | gawk --csv -F';' '{ print $2 }'
gawk: warning: assignment to FS/FIELDWIDTHS/FPAT has no effect when using --csv
```

区切りがカンマ以外の表は、`--csv` を使わずに `-F` か `FPAT` で読む。

## `FPAT`: フィールドの形で指定する

`FPAT` は、区切りではなく、フィールドの形を正規表現で指定する。引用符でくくった部分と、カンマを含まない部分のどちらかを、フィールドとみなす。

```console
$ gawk -v FPAT='([^,]+)|("[^"]+")' '{ print $2 }' quoted.csv
note
"likes tea, not coffee"
"said ""hello"" twice"
plain
```

**`FPAT` は、引用符を取り除かない**。`--csv` と違って、フィールドには引用符がそのまま残り、中の `""` も `""` のままである。引用符を取り除く必要がある場合は、`gsub()` などで後から処理する。

## `FIELDWIDTHS`: 桁位置で切る

固定幅のレコードは `FIELDWIDTHS` に各フィールドの幅を空白で並べて指定する。`fixed.txt` の名前は 8 桁、部署は 5 桁、年齢は 2 桁である。

```console
$ gawk -v FIELDWIDTHS='8 5 2' '{ print $1 "|" $2 "|" $3 }' fixed.txt
alice   |dev  |31
bob     |ops  |45
carol   |dev  |28
```

幅の数え方は、ロケールが UTF-8 のときは文字単位である。

## どれを使うか

| 入力 | 使うもの |
|---|---|
| 引用符つきの標準的な CSV | `--csv` |
| 区切りが決まった単純な表 | `-F` または `FS` |
| 区切りでは切れず、形で切るしかないもの | `FPAT` |
| 桁位置で並んだ表 | `FIELDWIDTHS` |

# 重複を除く、転置する、2 つのファイルを突き合わせる

テキストの整形で繰り返し出てくる処理を、ワンライナーにまとめた。

## 重複する行を除く

並べ替えずに、最初に出た行だけを残す。

```console
$ gawk '!seen[$0]++' dup.txt
apple
banana
cherry
```

特定の列だけで重複を判定するなら、その列をキーにする。

```console
$ gawk '!seen[$1]++' staff.txt
alice 4.00 10
bob 3.75 0
carol 4.50 22
dave 4.00 0
erin 5.00 12
```

## 行と列を入れ替える（転置）

```console
$ cat matrix.txt
1 2 3
4 5 6
$ gawk '{ for (i = 1; i <= NF; i++) m[NR, i] = $i; if (NF > nf) nf = NF } END { for (i = 1; i <= nf; i++) { s = ""; for (j = 1; j <= NR; j++) s = s (j > 1 ? " " : "") m[j, i]; print s } }' matrix.txt
1 4
2 5
3 6
```

## 2 つのファイルを突き合わせる: `NR == FNR`

最初のファイルを配列に覚えておいて、2 つ目のファイルの行と照らす。2 つのファイルを渡すと、最初のファイルを読んでいるあいだだけ、`NR` と `FNR` が等しい。

```console
$ printf 'alice 100\ncarol 250\n' > bonus.txt
$ gawk 'NR == FNR { bonus[$1] = $2; next } $1 in bonus { print $1, $2, bonus[$1] }' bonus.txt staff.txt
alice 4.00 100
carol 4.50 250
```

`$1 in bonus` は、`staff.txt` の名前が `bonus.txt` にあるかを調べている。ない名前の行は出力されない。

## 空行を除く、先頭と末尾の空白を除く

```console
$ printf 'a\n\n  b  \n\nc\n' | gawk 'NF'
a
  b  
c
$ printf '  b  \n' | gawk '{ gsub(/^[ \t]+|[ \t]+$/, ""); print "[" $0 "]" }'
[b]
```

`NF` が 0 の行は偽になるので、`NF` だけのパターンで空行を除ける。

## 単語の出現頻度

```console
$ cat words.txt
the quick brown fox
jumps over the lazy dog
the end
$ gawk '{ for (i = 1; i <= NF; i++) w[tolower($i)]++ } END { PROCINFO["sorted_in"] = "@val_num_desc"; for (k in w) print w[k], k }' words.txt | head -1
3 the
```

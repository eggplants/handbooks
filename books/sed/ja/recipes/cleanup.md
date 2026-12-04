# 空白と空行を整える

`dirty.txt` には行末の空白と、連続する空行がある。`cat -A` で見ると、タブは `^I`、行末は `$` で見える。

```console
$ cat -A dirty.txt
name = alice   $
$
$
$
city = tokyo^I$
$
  done  $
```

## 行末の空白を取り除く

```console
$ sed 's/[[:space:]]*$//' dirty.txt | cat -A
name = alice$
$
$
$
city = tokyo$
$
  done$
```

`[[:space:]]*$` は行末の連続する空白とタブに一致する。

## 行頭と行末の両方を取り除く

```console
$ sed 's/^[[:space:]]*//;s/[[:space:]]*$//' dirty.txt | cat -A
name = alice$
$
$
$
city = tokyo$
$
done$
```

## 空行を捨てる

```console
$ sed '/^$/d' dirty.txt
name = alice   
city = tokyo	
  done  
```

空白だけの行も捨てるには `/^[[:space:]]*$/d` にする。

## 連続する空行を 1 行にまとめる

```console
$ sed '/./,/^$/!d' dirty.txt | cat -A
name = alice   $
$
city = tokyo^I$
$
  done  $
```

`/./,/^$/` は空でない行から、次の空行までの範囲である。`!d` で、その範囲の外を捨てる。つまり、連続する空行の 2 行目以降は、捨てられる。ファイルの先頭にある空行も、範囲の外なので捨てられる。

## 行番号を付ける

`=` で行番号を独立した行として出力し、`N` でつなぐと、`cat -n` に近い出力になる。

```console
$ sed = fruits.txt | sed 'N;s/\n/\t/' | head -3
1	apple
2	banana
3	cherry
```

## CRLF を LF に直す

```console
$ printf 'a\r\nb\r\n' | sed 's/\r$//' | od -c | head -1
0000000   a  \n   b  \n
```

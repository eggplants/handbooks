# 文字クラスと GNU の拡張記法

## `[...]`: 文字の集合

角括弧で囲むと、その中のどれか 1 文字に一致する。`^` で始めると、否定になる。範囲は `-` でつなぐ。

```console
$ echo 'cat cot cut' | sed 's/c[ao]t/X/g'
X X cut
$ echo 'a1b2' | sed 's/[^0-9]//g'
12
$ echo 'abc-123' | sed 's/[a-c]/_/g'
___-123
```

`]` 自体を含めたいときは、先頭に置く。`-` は先頭か末尾に置く。角括弧の中では、`.` や `*` は特別な意味を持たず、文字になる。`]-.` のように、`]` のあとに `-` を書くと範囲の指定と読まれて、エラーになる。

```console
$ echo 'a]b-c.d' | sed 's/[].-]/_/g'
a_b_c_d
$ echo 'a]b-c.d' | sed 's/[]-.]/_/g'
sed: -e expression #1, char 11: Invalid range end
```

## `[[:alpha:]]`: 名前付きの文字クラス

角括弧の中に `[:名前:]` と書くと、文字の種類を指せる。

| 書き方 | 文字の種類 |
|---|---|
| `[:digit:]` | 数字 |
| `[:alpha:]` | 英字 |
| `[:alnum:]` | 英数字 |
| `[:upper:]` | 英大文字 |
| `[:lower:]` | 英小文字 |
| `[:space:]` | 空白（スペース、タブ、改行など） |
| `[:blank:]` | スペースとタブ |
| `[:punct:]` | 句読点や記号 |

角括弧は 2 重に書く。`[:digit:]` だけでは文字クラスにならず、`:`、`d` などの文字の集合になってしまうためである。

```console
$ echo 'tel 03-1234-5678' | sed 's/[[:digit:]]\+/N/g'
tel N-N-N
$ echo '  indent' | sed 's/^[[:space:]]*//'
indent
```

## GNU の拡張記法

GNU sed はよく使う文字クラスの短縮形を用意している。

| 書き方 | 意味 |
|---|---|
| `\w` | 英数字とアンダースコア（`[_[:alnum:]]`） |
| `\W` | `\w` 以外の文字 |
| `\s` | 空白（`[[:space:]]`） |
| `\S` | 空白以外の文字 |
| `\b` | 単語の境目 |
| `\B` | 単語の境目でない位置 |
| `\<` | 単語の先頭 |
| `\>` | 単語の末尾 |
| `` \` `` | パターン空間の先頭 |
| `\'` | パターン空間の末尾 |

`\b` や `\<` は文字ではなく位置に一致する。単語の一部ではなく、単語全体だけを置き換えるときに使う。

```console
$ echo 'cat concat cat' | sed 's/cat/X/g'
X conX X
$ echo 'cat concat cat' | sed 's/\bcat\b/X/g'
X concat X
$ echo 'cat concat cat' | sed 's/\<cat\>/X/g'
X concat X
```

`\w` や `\s` は GNU の拡張で、POSIX の sed にはない。移植が必要なスクリプトでは、`[[:alnum:]_]` や `[[:space:]]` と書く。

## 文字を番号や名前で書く

`\t`（タブ）や `\n`（改行）のほか、文字を番号で指す書き方がある。

| 書き方 | 意味 |
|---|---|
| `\n` | 改行 |
| `\t` | タブ |
| `\xHH` | 16 進数 HH の文字 |
| `\oNNN` | 8 進数 NNN の文字 |
| `\dNNN` | 10 進数 NNN の文字 |
| `\cX` | Control-X |

```console
$ printf 'a\tb\n' | sed 's/\t/<TAB>/'
a<TAB>b
$ echo 'abc' | sed 's/\x62/X/'
aXc
```

## 改行を含む正規表現

パターン空間に複数の行が入っているとき、`\n` は行の境目に一致する。[「`n` / `N` / `D` / `P`: 複数行を扱う」](../hold/multiline.md)で、実際に使う。

```console
$ printf 'a\nb\n' | sed 'N;s/\n/+/'
a+b
```

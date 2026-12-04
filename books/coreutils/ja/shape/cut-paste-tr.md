# `cut` / `paste` / `tr`: 列と文字を扱う

```console
$ cut -d, -f1,3 p.csv
alice,tokyo
bob,osaka
$ cut -d, -f2- p.csv
30,tokyo
25,osaka
$ cut -c1-5 p.csv
alice
bob,2
$ cut -d' ' -f1,9 access.log | head -n 3
192.0.2.10 200
192.0.2.11 200
192.0.2.10 200
$ cut -d, -f1,3 --output-delimiter=' / ' p.csv
alice / tokyo
bob / osaka
```

`cut` は`-f` で区切り文字（`-d`）で区切った列を、`-c` で文字位置を、`-b` でバイト位置を切り出す。`3-` は 3 列目以降、`-3` は 3 列目まで、`1,3` は 1 列目と 3 列目である。区切り文字を 1 つに限った動作で、空白が連続する列を分けるのには向かない。

**`cut` は列を指定した順に並べ替えない。** `-f3,1` と書いても、出力は 1 列目、3 列目の順になる。

```console
$ cut -d, -f3,1 p.csv
alice,tokyo
bob,osaka
$ awk -F, '{print $3, $1}' p.csv
tokyo alice
osaka bob
```

順序を変えたいときは、`awk` を使う。

## `paste`: ファイルを列として貼り合わせる

```console
$ paste l1 l2
a	1
b	2
c	3
$ paste -d, l1 l2
a,1
b,2
c,3
$ paste -s l1
a	b	c
$ paste -sd, l1
a,b,c
```

`paste` は複数のファイルの同じ行番号の行を、タブでつないで出す。`-s` は1 ファイルのすべての行を 1 行に並べる。`-d` は区切りの文字である。`paste -sd, file` は行を区切り文字でつなぐときの定番である。

## `tr`: 文字を置き換える、消す、まとめる

```console
$ echo 'Hello World' | tr a-z A-Z
HELLO WORLD
$ echo 'Hello World' | tr -d 'lo'
He Wrd
$ echo 'a   b    c' | tr -s ' '
a b c
$ echo 'hello' | tr -c 'a-z' '_'
hello_
$ printf 'a,b,c\n' | tr ',' '\n'
a
b
c
$ echo 'Hello' | tr '[:lower:]' '[:upper:]'
HELLO
```

`tr` は標準入力だけを読み、ファイル名を引数にできない。`tr 集合1 集合2` は集合 1 の文字を、集合 2 の同じ位置の文字に置き換える。`-d` は消す、`-s` は連続を 1 つにまとめる、`-c` は集合の補集合を対象にする。`[:lower:]`、`[:digit:]` のように、文字クラスも使える。

**`tr` はマルチバイト文字を 1 文字として扱わない。** 日本語を含むテキストではバイト単位で置き換わって、文字が壊れることがある。

```console
$ echo 'こんにちは' | tr 'こ' 'x'
xxxx�xxx�xx�xx�
```

## uutils では

`cut` は列を並べ替えず、`tr` は日本語を壊す。この二つの挙動も GNU と同じである。

```console
$ cut -d, -f3,1 p.csv
alice,tokyo
bob,osaka
$ paste -sd, l1
a,b,c
$ tr -s ' ' < <(echo 'a   b    c')
a b c
$ echo 'こんにちは' | tr 'こ' 'x'
xxxx�xxx�xx�xx�
```

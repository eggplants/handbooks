# ユーザー定義関数と `@include`

同じ処理を何度も書いている。しきい値の判定や、日付の整形のように、プログラムの中で繰り返し出てくる部品を、関数にまとめたい。

## 関数を定義する

`function 名前(引数, …) { … }` で定義する。値を返すには `return` を使う。`func` と略してもよい。

```console
$ gawk 'function max(a, b) { return a > b ? a : b } BEGIN { print max(3, 7) }'
7
```

関数はプログラムのどこに書いてもよく、定義より前の行から呼べる。再帰もできる。

```console
$ gawk 'function fact(n) { return n <= 1 ? 1 : n * fact(n - 1) } BEGIN { print fact(10), fact(20) }'
3628800 2432902008176640000
```

## 引数と、ローカル変数

スカラー（数値や文字列）の引数は、値のコピーが渡される。関数の中で書き換えても、呼び出し側には影響しない。配列は、参照が渡されるので、関数の中で変えた要素は、呼び出し側に残る。

```console
$ gawk 'function fill(arr) { arr["k"] = "v" } function bump(n) { n++ } BEGIN { fill(a); bump(x); print a["k"], x + 0 }'
v 0
```

awk には、ローカル変数を宣言する構文がない。代わりに、**呼び出しで渡さない引数を、ローカル変数として使う**。慣習として、引数のあとに空白を余分に入れて、ローカル変数を区別する。

```console
$ gawk 'function add(a, b,   tmp) { tmp = a + b; return tmp } BEGIN { print add(1, 2), "[" tmp "]" }'
3 []
```

`tmp` は `add` の中だけの変数で、`BEGIN` からは見えない。ローカル変数として宣言し忘れると、グローバル変数になり、呼び出し側の同じ名前の変数を書き換える。

## 間接呼び出し: `@名前()`

関数の名前を文字列の変数に入れて、`@変数名(引数)` で呼べる。呼び出す関数を、実行時に切り替えられる。

```console
$ gawk 'function sq(x) { return x * x } function twice(f, v) { return @f(@f(v)) } BEGIN { print twice("sq", 3) }'
81
```

## `@include`: ファイルに分ける

関数をファイルにまとめて、`@include "ファイル名"` で取り込める。`@include` は、規則や関数の外に書く。`BEGIN` の中に書くと構文エラーになる。ファイルは `AWKPATH` の中のディレクトリから探される。

```console
$ cat > mylib.awk <<'EOF'
function max(a, b) { return a > b ? a : b }
EOF
$ cat > main.awk <<'EOF'
@include "mylib.awk"
BEGIN { print max(3, 7) }
EOF
$ gawk -f main.awk
7
```

gawk は `getopt`、`join`、`ctime`、`readfile`、`assert` など、よく使う関数のライブラリを同梱している。`@include "getopt"` のように、拡張子を省いて取り込める。

# `@namespace` / `--sandbox`: 名前空間と実行の制限

ほかの人が書いた関数のライブラリを取り込むと、同じ名前の関数や変数がぶつかる。gawk は名前に接頭辞を付けて別々の空間に分ける、名前空間を持っている。外から受け取ったプログラムを動かすときには、`--sandbox` で、実行できることを制限できる。

## `@namespace`: 名前空間を分ける

`@namespace "名前"` を書くと、そのあとに定義する関数と、特別でない変数は、名前空間の中に置かれる。外からは `名前::識別子` と書いて参照する。

```console
$ cat > lib.awk <<'EOF'
@namespace "mylib"
function double(x) { return x * 2 }
EOF
$ cat > use.awk <<'EOF'
@include "lib.awk"
BEGIN { print mylib::double(21) }
EOF
$ gawk -f use.awk
42
```

`@namespace` を書くと、次の `@namespace` までが、その名前空間になる。`@include` で取り込んだファイルは `@namespace "awk"` から始まるものとして扱われる。取り込む側の名前空間のまま取り込みたいときは、`@nsinclude` を使う。

名前空間の中で `counter` と書いた変数は、`acme::counter` という名前になる。標準の名前空間 `awk` に戻せば、`counter` と `acme::counter` が別の変数だと分かる。

```console
$ gawk '@namespace "acme"
BEGIN { counter = 5; print counter, acme::counter }
@namespace "awk"
BEGIN { print counter + 0, acme::counter }'
5 5
0 5
```

`NF`、`NR`、`ENVIRON` のような gawk の組み込み変数と、`length()` のような組み込み関数は、どの名前空間にいても、`awk` の名前空間のものとして扱われる。

## `--sandbox`: 実行できることを制限する

`--sandbox`（`-S`）を付けると、`system()`、`print` と `printf` のリダイレクト（`>`、`>>`、`|`）、`getline` によるファイルやコマンドの読み込み、`@load` による拡張の読み込みができなくなる。外から受け取ったプログラムを動かすときの備えになる。

```console
$ gawk --sandbox 'BEGIN { system("echo hi") }'
gawk: cmd. line:1: fatal: 'system' function not allowed in sandbox mode
$ gawk --sandbox 'BEGIN { print "x" > "/tmp/zz" }'
gawk: cmd. line:1: fatal: redirection not allowed in sandbox mode
$ gawk --sandbox '{ print $1 }' staff.txt | head -2
alice
bob
```

入力ファイルを読んで、標準出力へ書く処理はこれまでどおり使える。

**`--sandbox` のもとでは、読めるファイルが起動時にコマンドラインで渡したものだけになる**。`BEGIN` の中で `ARGV` に新しいファイル名を足すことも、制限される。

```console
$ gawk --sandbox 'BEGIN { ARGV[1] = "staff.txt"; ARGC = 2 } { n++ } END { print n }' nofile
gawk: cmd. line:1: fatal: cannot add a new file (staff.txt) to ARGV in sandbox mode
```

# シバンと `ARGV`: スクリプトにして引数を受け取る

毎週使う集計を、`./report.awk` と打つだけで動かしたい。awk のプログラムもほかのスクリプト言語と同じく、シバン（`#!`）で実行ファイルにできる。

## シバンで実行ファイルにする

先頭行に `#!/usr/bin/gawk -f` と書き、実行権限を付ける。`gawk` のパスは環境で違うので、`env` を経由する書き方が移植しやすい。

```console
$ cat > report.awk <<'EOF'
#!/usr/bin/env -S gawk -f
# 残業のある人の名前を出す
$3 > 0 { print $1 }
EOF
$ chmod +x report.awk
$ ./report.awk staff.txt
alice
carol
erin
```

`env -S` は、1 行のシバンに複数の引数（`gawk` と `-f`）を渡すために使う。

## `ARGC` / `ARGV`: コマンドラインの引数を読む

gawk に渡した引数は配列 `ARGV` に入る。`ARGV[0]` は `gawk` で、プログラム本体と、`-f` などのオプションは含まれない。個数は `ARGC` である。

```console
$ gawk 'BEGIN { for (i = 0; i < ARGC; i++) print i, ARGV[i] }' staff.txt x=1
0 gawk
1 staff.txt
2 x=1
```

gawk は `BEGIN` のあとに `ARGV[1]` から順に取り出して、ファイルとして読む。そのため、`BEGIN` の中で `ARGV` を書き換えれば、読むファイルを変えられる。

```console
$ gawk 'BEGIN { ARGV[1] = "staff.txt"; ARGC = 2 } END { print NR }' nofile
5
```

## オプションを解析する: `getopt` ライブラリ

スクリプトに `-v` 以外の独自のオプションを持たせたいときは、gawk が同梱する `getopt` ライブラリを `@include` で読み込む。

```console
$ cat > greet.awk <<'EOF'
#!/usr/bin/env -S gawk -E
@include "getopt"
BEGIN {
  while ((c = getopt(ARGC, ARGV, "n:u")) != -1) {
    if (c == "n") name = Optarg
    else if (c == "u") upper = 1
  }
  msg = "hello, " name
  print upper ? toupper(msg) : msg
}
EOF
$ chmod +x greet.awk
$ ./greet.awk -n alice
hello, alice
$ ./greet.awk -u -n alice
HELLO, ALICE
```

`getopt()` は、読み終えたオプションの位置を `Optind` に入れる。`@include` は、`AWKPATH` の中から `getopt.awk` を探して、その場に取り込む。

## 注意: シバンに `-f` を使うと、`-n` のような名前のオプションが `gawk` に取られる

**シバンの `-f` はスクリプトに渡したオプションのうち、gawk のオプションと同じ名前のものを、gawk が自分のオプションとして読んでしまう**。`-n` は gawk の `--non-decimal-data` にあたるので、`-n alice` の `alice` は値として届かない。上の例のシバンに `-E` を使ったのは、そのためである。`-E` は `-f` と同じくプログラムをファイルから読み、それ以降の引数を、そのままプログラムに渡す。

```console
$ sed 's/ -E$/ -f/' greet.awk > greet-f.awk
$ chmod +x greet-f.awk
$ ./greet-f.awk -n alice
hello, 
```

`-E` を使うと、ファイルの位置の `変数=値` による代入は使えなくなる。

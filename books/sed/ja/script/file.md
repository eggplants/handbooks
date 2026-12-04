# `-f`: スクリプトをファイルに書く

コマンドが 3 つを超えるときや、複雑な処理を繰り返し使うときは、スクリプトをファイルに書く。拡張子は、`.sed` にする慣習がある。ファイルの中ではコマンドを改行で区切り、`#` でコメントを書ける。

```console
$ cat > fix.sed <<'EOF'
# 設定ファイルを本番向けに直す
s/localhost/example.com/
s/^debug=.*/debug=false/
/^port=/s/8080/80/
EOF
$ sed -f fix.sed server.conf
# server settings
port=80
host=example.com
debug=false
log_level=info
```

`-f -` と書くと、標準入力からスクリプトを読む。

## シバンで、実行できるスクリプトにする

ファイルの先頭に、シバン（`#!`）を書くと、sed のスクリプトを、実行できるファイルにできる。

```console
$ cat > upper.sed <<'EOF'
#!/usr/bin/env -S sed -f
s/hello/HELLO/
EOF
$ chmod +x upper.sed
$ ./upper.sed hello.txt
HELLO world
HELLO sed
goodbye world
```

`env -S` を使うのは、シバンの行に複数の引数を書けない OS があるためである。`-S` は 1 つの引数を空白で分割して、複数の引数にする。`/usr/bin/sed` のように直接書くなら、`#!/usr/bin/sed -f` と書く。

**シバンに書く `-f` は必ず最後に置く。** `#!/usr/bin/sed -nf` のように、`-n` と `-f` を組み合わせるときは、`f` を最後に置く。`-f` はあとに続く文字列をファイル名として受け取り、シバンの後ろに、スクリプトのファイル名が付くためである。

```console
$ cat > only.sed <<'EOF'
#!/usr/bin/env -S sed -nf
/hello/p
EOF
$ chmod +x only.sed
$ ./only.sed hello.txt
hello world
hello sed
```

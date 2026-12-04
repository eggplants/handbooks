# `s`: 文字列を置換する

設定ファイル `server.conf` の `localhost` を本番のホスト名に変えたいとする。

```console
$ cat server.conf
# server settings
port=8080
host=localhost
debug=false
log_level=info
```

`s` コマンドは `s/探す文字列/置き換える文字列/` の形で書く。

```console
$ sed 's/localhost/example.com/' server.conf
# server settings
port=8080
host=example.com
debug=false
log_level=info
```

出力では `host=example.com` に変わったが、`server.conf` 自体は変わっていない。確かめてみる。

```console
$ grep host server.conf
host=localhost
```

sed は入力のファイルを読むだけで、書き換えるのは出力である。結果を残したいときは、リダイレクトで別のファイルに保存する。

```console
$ sed 's/localhost/example.com/' server.conf > server.new
$ grep host server.new
host=example.com
```

入力と同じファイルにリダイレクトすると、シェルが先にファイルを空にするので、中身が消える。ファイルを直接書き換えたいときは、[「`-i`: ファイルを書き換える」](in-place.md)の方法を使う。

## 最初の一致だけが置き換わる

`s` は各行の最初に一致した部分だけを置き換える。同じ行に何度も現れるとき、すべてを置き換えるには `g` フラグを付ける。

```console
$ echo 'a-b-c-d' | sed 's/-/+/'
a+b-c-d
$ echo 'a-b-c-d' | sed 's/-/+/g'
a+b+c+d
```

`g` のほかにもフラグがある。詳しくは[「`s`: 置換」](../subst/README.md)の章で説明する。

## 標準入力から読む

ファイル名を省くと、sed は標準入力を読む。ほかのコマンドの出力を、パイプで渡せる。

```console
$ echo 'hello world' | sed 's/world/sed/'
hello sed
```

## 区切り文字は `/` でなくてもよい

パスのように `/` を含む文字列を置き換えるとき、`/` をすべてバックスラッシュで打ち消すと読みにくい。`s` の直後の文字が区切り文字になるので、ほかの文字に変えられる。

```console
$ echo '/usr/local/bin' | sed 's/\/usr\/local/\/opt/'
/opt/bin
$ echo '/usr/local/bin' | sed 's|/usr/local|/opt|'
/opt/bin
```

区切りに使える文字は `|`、`#`、`,`、`:` など、置き換えの文字列に現れない文字である。

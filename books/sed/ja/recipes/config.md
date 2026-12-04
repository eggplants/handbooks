# 設定ファイルの値を書き換える

`server.conf` の `port` を 8080 から 80 に変えたい。`key=value` 形式のファイルでは行の先頭を `key=` で絞ると、ほかの行に影響しない。

```console
$ sed -i.bak 's/^port=.*/port=80/' server.conf
$ cat server.conf
# server settings
port=80
host=localhost
debug=false
log_level=info
```

`^port=` で行頭の `port=` に一致させ、`.*` で行末までを置き換える。元の値を知らなくても書き換えられる。`-i.bak` で元のファイルを残した。

## 値が見つからなければ行を足す

`s` は一致する行がなければ何もしない。キーがないときに末尾へ足すには、先に `grep -q` で有無を確かめる。

```console
$ grep -q '^timeout=' server.conf || echo 'timeout=30' >> server.conf
$ tail -2 server.conf
log_level=info
timeout=30
```

## 行のコメントアウトとコメント解除

```console
$ sed 's/^debug=/# debug=/' server.conf
# server settings
port=80
host=localhost
# debug=false
log_level=info
timeout=30
$ printf '# debug=false\n' | sed 's/^# *\(debug=\)/\1/'
debug=false
```

`^#` を付けるのも外すのも `s` で書ける。複数の行にまとめて適用するときは、アドレスで範囲を絞る。

```console
$ sed '/^host=/,/^log_level=/s/^/# /' server.conf
# server settings
port=80
# host=localhost
# debug=false
# log_level=info
timeout=30
```

## セクションの中だけを書き換える

INI 形式の設定ファイルで、特定のセクションの値だけを書き換えるには、範囲指定を使う。

```console
$ printf '[db]\nport=1\n[web]\nport=2\n' | sed '/^\[web\]/,/^\[/s/^port=.*/port=80/'
[db]
port=1
[web]
port=80
```

`[web]` から次のセクションの見出し（`[`）までの範囲だけが対象になる。範囲の終わりの見出しの行は `port=` を含まないので、そのまま出力される。

**セクションが最後のセクションのとき、範囲はファイルの終わりまで続く。** 今の例で、`[web]` のあとにセクションがなくても、同じように動く。

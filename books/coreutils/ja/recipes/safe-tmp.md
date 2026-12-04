# 途中で止まっても壊さない更新

設定ファイルを書き換えるスクリプトが、途中で落ちた。ファイルが半分だけ書かれた状態で残ると、次に読んだプログラムが壊れる。

```console
$ tmp=$(mktemp ./app.conf.XXXXXX) && sed 's/80/8080/' app.conf > "$tmp" && mv "$tmp" app.conf; cat app.conf
port=8080
```

一時ファイルを、同じディレクトリに `mktemp` で作り、完成してから `mv` で置き換える。同じファイルシステムの中の `mv` は名前の付け替えで、一瞬で終わるので、読む側は、古い内容か新しい内容のどちらかだけを見る。`/tmp` に作ると、別のファイルシステムになる場合があり、`mv` がコピーになって、この性質を失う。

## 後始末を `trap` で確実にする

```sh
#!/bin/sh
set -eu
tmp=$(mktemp ./app.conf.XXXXXX)
trap 'rm -f "$tmp"' EXIT
sed 's/80/8080/' app.conf > "$tmp"
mv "$tmp" app.conf
trap - EXIT
```

`trap '...' EXIT` はスクリプトがどう終わっても（エラーでも）一時ファイルを消す。`mv` が成功したあとは、`trap - EXIT` で解除する。

## 権限を保つ

`mktemp` は権限 600 でファイルを作る。置き換えるファイルの権限を引き継ぐには、`chmod --reference` を使う。

```console
$ chmod 644 app.conf; ls -l app.conf | cut -d' ' -f1
-rw-r--r--
$ tmp=$(mktemp ./app.conf.XXXXXX); echo 'port=9090' > "$tmp"; ls -l "$tmp" | cut -d' ' -f1
-rw-------
$ chmod --reference=app.conf "$tmp" && mv "$tmp" app.conf; ls -l app.conf | cut -d' ' -f1
-rw-r--r--
```

## uutils では

ここで使ったコマンドは、uutils でも GNU と同じ出力になる。

```console
$ tmp=$(mktemp ./app2.conf.XXXXXX); echo x > "$tmp"; chmod --reference=app.conf "$tmp"; ls -l "$tmp" | cut -d' ' -f1; rm "$tmp"
-rw-r--r--
```

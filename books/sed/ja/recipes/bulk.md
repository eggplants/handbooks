# 複数のファイルをまとめて書き換える

`src` の下の `.conf` ファイルの `port=8080` をすべて `port=80` に変えたい。

## 変更を確かめてから書き換える

`-i` を付ける前に、`diff` で、何が変わるかを見る。`<(…)` はコマンドの出力をファイルのように渡す、bash と zsh の書き方である。

```console
$ diff src/a.conf <(sed 's/^port=8080$/port=80/' src/a.conf)
1c1
< port=8080
---
> port=80
```

## `find` と `xargs`

```console
$ find src -name '*.conf' -print0 | xargs -0 sed -i 's/^port=8080$/port=80/'
$ grep -r '^port' src | sort
src/a.conf:port=80
src/my file.conf:port=80
src/sub/c.conf:port=80
```

`-print0` と `xargs -0` の組み合わせは、空白を含むファイル名（`my file.conf`）も、そのまま渡せる。`-print0` を使わずに `xargs` に任せると、`my file.conf` は `my` と `file.conf` の 2 つに分かれてしまう。

## `grep -l` で絞ってから書き換える

置換が起きないファイルまで、書き換える必要はない。`-i` は置換が起きなくてもファイルを作り直すので、更新日時が変わる。一致するファイルだけを対象にするには、`grep -l` を使う。

```console
$ cp -r src src2
$ grep -rlZ 'host=localhost' src2 | xargs -0 sed -i 's/host=localhost/host=example.com/'
$ grep -r 'host=' src2 | sort
src2/a.conf:host=example.com
```

`-Z` はファイル名の区切りを NUL にして、`xargs -0` に合わせる。

## バックアップを残す

大量のファイルに `-i` を使うときは、バックアップを残しておく。`-i.bak` なら、元のファイルが `.bak` で残る。

```console
$ find src2 -name '*.conf' -print0 | xargs -0 sed -i.bak 's/^debug=true$/debug=false/'
$ find src2 -name '*.bak' | sort
src2/a.conf.bak
src2/my file.conf.bak
src2/sub/c.conf.bak
```

1 つの `sed -i` に何個のファイルを渡しても、`-i` が `-s` を含むので、行番号や範囲はファイルごとに数えられる。結果は 1 つずつ書き換えた場合と同じになる。

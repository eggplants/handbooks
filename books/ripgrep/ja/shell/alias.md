# `rg` が別のコマンドになっているとき

`rg` を実行したのに、ripgrep が動かない。シェルの alias や、同じ名前の別のコマンドが、`rg` を奪っていることがある。Zsh のフレームワーク Oh My Zsh の Rails プラグインは、`rails generate` の alias として `rg` を設定する。

まず、`type -a rg` や `which rg` で、`rg` が何を指しているかを確かめる。

## alias を一時的に避ける

alias を無視して、ripgrep の `rg` を呼ぶには、`command rg` と書くか、`rg` の前にバックスラッシュを付ける。

```console
$ printf 'shopt -s expand_aliases\nalias rg="echo not-ripgrep"\nrg TODO\ncommand rg --version | head -1\n\\rg --version | head -1\n' > alias-test.sh
$ bash alias-test.sh
not-ripgrep TODO
ripgrep 16.0.0 (rev 669cb4c755)
ripgrep 16.0.0 (rev 669cb4c755)
```

1 行目の `rg TODO` は alias が実行されたが、`command rg` と `\rg` は、ripgrep が実行された。`/usr/local/bin/rg` のように、フルパスで呼ぶ方法もある。

## alias を恒久的に外す

シェルの設定ファイルの末尾に、`unalias rg` を書くと、alias が外れる。Oh My Zsh の Rails プラグインが原因なら、`plugins` から外す。

別名の alias を作る方法もある。ripgrep 用に、衝突しない名前を付ける。

```sh
alias ripgrep='command rg'
```

## 自分用の alias より設定ファイルを使う

`rg` に毎回オプションを付けたいときは、alias よりも、設定ファイルのほうが向いている。alias は、スクリプトや、ほかのプログラムが呼ぶ `rg` には効かないからである（[「設定ファイル」](../config/README.md)）。

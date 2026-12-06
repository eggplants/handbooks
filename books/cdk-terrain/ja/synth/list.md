# `cdktn list`: スタックを一覧する

アプリケーションにスタックがいくつあるか、その名前は何かを知りたいときは、`cdktn list` を使う。`cdktn diff` や `cdktn deploy` にスタックの名前を渡すときの、確認にも使える。

```console
$ cd ~/multi
$ cdktn list

Stack name                              Path
app                                     cdktf.out/stacks/app
base                                    cdktf.out/stacks/base
```

`Path` は、合成したスタックの置き場所である。`cdktn list` は、アプリケーションを実行してスタックを合成してから、`manifest.json` を読んで一覧を作る。出力先は `-o`、`--output` で変えられる。

```console
$ cdktn list --output list-only.out

Stack name                              Path
app                                     list-only.out/stacks/app
base                                    list-only.out/stacks/base
```

`-a`、`--app` で、アプリケーションを実行するコマンドも変えられる。

シェルの補完は `cdktn list` を呼ばずに、`cdktf.out/manifest.json` からスタックの名前を読む。そのため、`cdktn diff` や `cdktn deploy` の引数をスタック名で補完するには、先に一度 `cdktn synth` を実行しておく（補完の入れ方は[「`cdktn` の導入」](../intro/install.md)）。

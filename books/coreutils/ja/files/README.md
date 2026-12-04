# ファイルの操作

ファイルを作り、動かし、消す。これらの操作はディレクトリとファイルの関係を変える。ファイルの「中身」ではなく、「名前」とその指すもの（i ノード）の関係を変える操作だと分かると、`mv` が速い理由も、`ln` の意味も、`rm` で容量が戻らないことがある理由も、一つの図で説明できる。

![名前と i ノード、そしてデータの関係](../images/inode.svg)

```console
$ ls -i access.log
2 access.log
$ ln access.log hard.log
$ ls -i access.log hard.log
2 access.log
2 hard.log
$ mv hard.log moved.log
$ ls -i moved.log
2 moved.log
```

`ls -i` はi ノード番号を出す。`ln` で作った別名は同じ i ノード番号を持つ。`mv` は同じファイルシステムの中では中身をコピーせず、名前を付け替えるだけである。

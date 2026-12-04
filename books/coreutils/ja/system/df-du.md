# `df` / `du`: ディスクの空きと使用量

「容量がいっぱいだ」と言われたら、まず `df` で、どのファイルシステムが埋まっているかを見て、次に `du` で、そこのどのディレクトリが大きいかを探る。

```console
$ df -h .
Filesystem      Size  Used Avail Use% Mounted on
tmpfs            64M  352K   64M   1% /home/alice/work
$ df -h --output=source,size,used,avail,pcent,target .
Filesystem      Size  Used Avail Use% Mounted on
tmpfs            64M  352K   64M   1% /home/alice/work
$ df -i .
Filesystem      Inodes IUsed   IFree IUse% Mounted on
tmpfs          1944861     7 1944854    1% /home/alice/work
$ df -T .
Filesystem     Type  1K-blocks  Used Available Use% Mounted on
tmpfs          tmpfs     65536   352     65184   1% /home/alice/work
```

`df` はファイルシステムごとの大きさ、使用量、空き、使用率、マウント先を出す。`-h` は人間向けの単位（1024 基準）、`-H` は 1000 基準である。`-i` は i ノードの使用量、`-T` はファイルシステムの種類、`--output` は出す列を選ぶ。引数にパスを渡すと、そのパスがあるファイルシステムだけを出す。

## `du`: ディレクトリごとの使用量

```console
$ du data
52	data/b
296	data/a
348	data
$ du -h data
52K	data/b
296K	data/a
348K	data
$ du -sh data
348K	data
$ du -h --max-depth=1 data
52K	data/b
296K	data/a
348K	data
$ du -a data
52	data/b/small
52	data/b
296	data/a/big
296	data/a
348	data
$ du -ch data/a data/b
296K	data/a
52K	data/b
348K	total
$ du --apparent-size -b data/a/big
300000	data/a/big
$ du -h data | sort -h | tail -n 3
52K	data/b
296K	data/a
348K	data
```

`du` はディレクトリを再帰的にたどって、ディスクの使用量を出す。`-s` は合計だけ、`--max-depth=N`（`-d N`）は N 階層までである。`-a` はファイルも、`-c` は最後に総計を出す。`--apparent-size` はディスク上のブロックでなく、ファイルの見かけの大きさを数える。

**`du` が出すのは、ファイルの大きさではなく、ディスクを占める大きさである。** 4 KiB のブロックの単位に切り上げるため、小さなファイルでも 4 KiB と出る。疎なファイルは見かけよりずっと小さく出る。

```console
$ truncate -s 10M sparse; ls -l sparse | cut -d' ' -f5; du -h sparse; du -h --apparent-size sparse
10485760
0	sparse
10M	sparse
```

## 大きなディレクトリを探す

```console
$ du -h --max-depth=1 . | sort -hr | head -n 4
352K	.
348K	./data
$ du -x -h --max-depth=1 . | sort -hr | head -n 3
352K	.
348K	./data
```

`du -h --max-depth=1 | sort -hr | head` は大きなディレクトリを探す定番である。`-x` は他のファイルシステムをたどらない。

## ファイルを消しても容量が戻らないとき

プロセスが開いたままのファイルは、`rm` で名前を消しても、プロセスが閉じるまでデータが残る。`df` の使用量は減らないのに、`du` で足りない、というときは、この状態を疑う。`lsof +L1` などで、開いたままのファイルを探す。

## uutils では

ここに挙げた例は uutils でも GNU と同じ出力になる。

```console
$ df -h --output=source,size,used,avail,pcent,target .
Filesystem      Size  Used Avail Use% Mounted on
tmpfs            64M  352K   64M   1% /home/alice/work
$ df -i .
Filesystem      Inodes IUsed   IFree IUse% Mounted on
tmpfs          1944861     8 1944853    1% /home/alice/work
$ du -h --max-depth=1 data
52K	data/b
296K	data/a
348K	data
$ du -sh data
348K	data
$ du --apparent-size -b data/a/big
300000	data/a/big
```

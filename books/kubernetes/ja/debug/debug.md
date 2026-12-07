# `kubectl debug`: 調べるためのコンテナを追加する

最小限のものだけを入れたイメージは、シェルも `ps` も `curl` も入れていない。`kubectl exec` で入ろうとすると、コマンドが見つからないと言われる。セキュリティのために、調べるための道具も入れていないことがある。

## シェルのないコンテナに、`kubectl exec` で入れない

シェルも入っていない `pause` のイメージで、Pod を作ってみる。

```console
$ kubectl run nosh --image=registry.k8s.io/pause:3.10
pod/nosh created
$ kubectl exec nosh -- sh
error: Internal error occurred: Internal error occurred: error executing command in container: failed to exec in container: failed to start exec "226c8a0278e87ccf60163392851d78fe2b810f0fcec775492dc06ada16c47122": OCI runtime exec failed: exec failed: unable to start container process: exec: "sh": executable file not found in $PATH
```

`sh` が見つからないというエラーになった。

## 一時的なコンテナを足す

`kubectl debug` は、動いている Pod に、エフェメラルコンテナを足す。エフェメラルコンテナは調べるために動いている Pod に追加するコンテナで、Pod の再起動も、元のコンテナの変更もなしに追加できる。道具の入ったイメージ（ここでは busybox）を指定して、調べたいコンテナの名前を `--target` に渡すと、対象のコンテナと PID の名前空間（Linux のプロセス ID の空間）が共有され、`ps` で相手のプロセスが見える。ファイルは `/proc/1/root` から読める。

```console
$ kubectl debug nosh --image=busybox:1.37 --target=nosh --container=debugger -- sh -c 'ps; echo; ls /proc/1/root'
Targeting container "nosh". If you don't see processes from this container it may be because the container runtime doesn't support this feature.
$ kubectl logs nosh -c debugger
PID   USER     TIME  COMMAND
    1 65535     0:00 /pause
   13 root      0:00 sh -c ps; echo; ls /proc/1/root
   19 root      0:00 ps

dev
etc
pause
proc
sys
var
```

`ps` に、元のコンテナの `/pause` のプロセスが PID 1 として見える。`/proc/1/root` はそのプロセスのルートのファイルシステムで、元のコンテナの中身が `ls` で見えている。

ここでは、一度だけコマンドを実行して、ログで読んだ。シェルで入るなら、`-i` と `-t` を付ける。

```console
$ kubectl debug -it nosh --image=busybox:1.37 --target=nosh -- sh
```

エフェメラルコンテナは一度足すと、Pod から外せない。Pod を作り直すまで残る。

## `--copy-to`: Pod を複製して、変えて調べる

起動しない Pod を調べたいときは、動かすコマンドを入れ替えた複製を作る。`--copy-to` で複製の名前を決め、`--container` で、入れ替えるコンテナを選び、`--image` とコマンドで、中身を変える。

```console
$ kubectl debug nosh --copy-to=nosh-debug --container=nosh --image=busybox:1.37 -- sleep 3600
$ kubectl exec nosh-debug -- ps
PID   USER     TIME  COMMAND
    1 65535     0:00 /pause
    7 root      0:00 sleep 3600
   13 root      0:00 ps
```

元の Pod には触らずに、別の名前の Pod で調べられる。`--copy-to` は、複製の中のコンテナどうしがプロセスの名前空間を共有するようにするので、`ps` の PID 1 には、Pod の `/pause` が出る。コマンドとイメージ以外は、元の Pod の設定が、複製に引き継がれる。調べ終わったら、複製を消す。

```console
$ kubectl delete pod nosh-debug
pod "nosh-debug" deleted from default namespace
```

## ノードを調べる

`kubectl debug node/ノード名` は、そのノードで、ノードのファイルシステムを `/host` にマウントした Pod を動かす。ノードにログインしなくても、ノードのファイルを調べられる。

```console
$ kubectl debug node/node1 -it --image=busybox:1.37
```

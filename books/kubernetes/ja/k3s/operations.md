# ノードの追加、バックアップ、アップグレード

クラスターは作って終わりではない。足りなくなれば、ノードを足す。壊れたときのために、状態のバックアップを取っておく。新しいバージョンが出たら、更新する。

この節の例は `node1`（server）に `node2`（agent）を加えた 2 ノードのクラスターで動かしている。

## ノードを追加する

agent を足すには、新しいマシンで、server の URL と、トークンを指定して、k3s を起動する。トークンは server の `/var/lib/rancher/k3s/server/node-token` にある。

```console
$ sudo cat /var/lib/rancher/k3s/server/node-token
K10449184439374ac6e965ab4af52e62f06985a01a74622f66c20275656caaa01cc::server:handbook-token
```

インストールスクリプトの環境変数 `K3S_URL` と `K3S_TOKEN` を渡すと、agent として入る。

```console
$ curl -sfL https://get.k3s.io | K3S_URL=https://192.168.100.11:6443 K3S_TOKEN=<トークン> sh -
```

`K3S_URL` があると、スクリプトは、agent として k3s を入れる。ノードのホスト名はクラスターの中で重複してはいけない。重複するときは、`K3S_NODE_NAME` で名前を決める。参加したノードは `kubectl get nodes` に現れる。

```console
$ kubectl get nodes
NAME    STATUS   ROLES           AGE   VERSION
node1   Ready    control-plane   30m   v1.37.2+k3s1
node2   Ready    <none>          29s   v1.37.2+k3s1
```

`ROLES` が `<none>` なのは、agent のノードである。server のノードには `control-plane` と出る。

ノードを外すときは、Pod を逃がしてから、ノードをクラスターから消す。

```console
$ kubectl drain node2 --ignore-daemonsets --delete-emptydir-data
node/node2 cordoned
Warning: ignoring DaemonSet-managed Pods: kube-system/svclb-traefik-0468dc76-c88p7
node/node2 drained
$ kubectl delete node node2
node "node2" deleted
$ kubectl get nodes
NAME    STATUS   ROLES           AGE   VERSION
node1   Ready    control-plane   30m   v1.37.2+k3s1
```

`kubectl delete node` は、ノードのパスワードを記録した Secret（`ノード名.node-password.k3s`）も消す。ノードのパスワードは、agent が起動時に作る、ノードごとの認証用の値である。外すときに `kubectl delete node` を忘れると、同じ名前のノードを入れ直したときに、パスワードが一致せず、参加を断られる。外したマシンで、agent の k3s を消すには、`/usr/local/bin/k3s-agent-uninstall.sh` を実行する。

## SQLite のバックアップ

既定のデータストアの SQLite は、特別なコマンドなしで、ディレクトリのコピーを取るだけで、バックアップできる（k3s を止めてからコピーすると、ファイルの状態がそろう）。server のトークンも一緒に保存する。トークンはデータストアの中の機密のデータを暗号化するのに使われる。バックアップから戻すときに、同じトークンがなければ、バックアップは使えない。

```console
$ sudo cp -a /var/lib/rancher/k3s/server/db /tmp/db-backup
$ sudo cp /var/lib/rancher/k3s/server/token /tmp/db-backup/token
$ sudo ls -l /tmp/db-backup
total 33864
-rw-r--r-- 1 root root 21135360 Dec  7 01:37 state.db
-rw-r--r-- 1 root root    32768 Dec  7 01:37 state.db-shm
-rw-r--r-- 1 root root 13501272 Dec  7 01:37 state.db-wal
-rw------- 1 root root       91 Dec  7 01:37 token
```

戻すときは、k3s を止めて、バックアップの内容を `/var/lib/rancher/k3s/server/db` に戻し、トークンも同じ値にして、起動する。

## 組み込みの etcd のバックアップ

組み込みの etcd を使うクラスター（`--cluster-init` で作ったクラスター）には、スナップショットの機能がある。スナップショットは既定では 12 時間ごとに自動で取られ、各 server ノードに 5 つまで残る。手動で取るには、`k3s etcd-snapshot save` を使う。ここでは、別に、`--cluster-init` で作った server（`etcd1`）で試す。

```console
$ k3s etcd-snapshot save --name demo 2>&1 | grep -E 'Saving|saved|Snapshot' | cut -c1-200
time="2026-12-07T01:40:26Z" level=info msg="Snapshot demo-etcd1-1796607627 saved."
$ k3s etcd-snapshot ls
Name                  Location                                                              Size    Created
demo-etcd1-1796607627 file:///var/lib/rancher/k3s/server/db/snapshots/demo-etcd1-1796607627 8294432 2026-12-07T01:40:27Z
```

スナップショットはノードの `${data-dir}/server/db/snapshots` に、ファイルとして保存される。ファイルはクラスターの外にコピーしておく。S3 互換のオブジェクトストレージに、自動で複製する設定もある。

スナップショットから戻すときは、k3s を止めて、`--cluster-reset` と、スナップショットのパスを指定した `k3s server` を実行する。

```console
$ k3s-killall.sh
$ k3s server --cluster-reset --cluster-reset-restore-path=<スナップショットのパス>
```

`Managed etcd cluster membership has been reset, restart without --cluster-reset flag now.` と表示されたら、`--cluster-reset` なしで、k3s をもう一度起動する。戻す操作は、クラスターの状態を巻き戻すので、外から接続しているクライアントは、先に止める。

## アップグレード

k3s のアップグレードは新しいバージョンのバイナリに置き換えて、再起動することである。インストールスクリプトを、`INSTALL_K3S_VERSION` を指定して、もう一度実行すれば、バイナリの入れ替えと再起動が行われる。

```console
$ curl -sfL https://get.k3s.io | INSTALL_K3S_VERSION=v1.37.3+k3s1 sh -
```

インストールスクリプトに渡した環境変数や引数は、再実行のときにも渡さないと、前回の値が失われる。設定は[「`config.yaml`: 起動オプションを設定ファイルに置く」](config.md)のように、設定ファイルに書いておくと、スクリプトの実行に依存しない。

アップグレードの順番は、server が先で、1 台ずつ、そのあとに agent である。Kubernetes のバージョンスキューポリシー（コンポーネント間のバージョン差の許容範囲）に従うため、マイナーバージョンは 1 つずつ上げる。1.35 から 1.37 へは 1.36 を経由する。

リリースのチャンネルを指定すると、バージョンを決めずに、チャンネルの最新版に更新できる。`INSTALL_K3S_CHANNEL` に、チャンネルの名前を指定する。`stable`（既定）は安定版、`latest` は最新版で、`v1.37` のような、マイナーバージョンごとのチャンネルもある。

多くのノードを手で更新するのが大変なら、Rancher が作った system-upgrade-controller を使うと、`Plan` というリソースに書いた手順で、クラスターの中から、ノードを順に更新できる。

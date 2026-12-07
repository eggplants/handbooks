# k3s でクラスターを立てる

クラスターが手元になければ、Kubernetes の話は読むだけで終わってしまう。本書では実行例をすべて k3s のクラスターで動かしている。

k3s は Kubernetes を軽くした Kubernetes ディストリビューションである。Kubernetes のコントロールプレーンの部品を一つの実行ファイルにまとめ、1 台のマシンで動かせるようにしている。開発は <https://github.com/k3s-io/k3s> で行われていて、Go で書かれ、ライセンスは Apache License 2.0 である。README は Kubernetes の適合性（conformance）を満たすディストリビューションだと説明している。

手元でクラスターを作る道具は、k3s のほかにも kind や minikube などがある。k3s を選んだのは、1 つのスクリプトで入り、Ingress（HTTP の入口）や永続ボリュームの仕組みが最初から入っていて、本書の実行例をそのまま試せるからである。

## インストールスクリプトで入れる

Linux のマシンではインストールスクリプトを実行する。スクリプトは root でなければ `sudo` を使う。

```console
$ curl -sfL https://get.k3s.io | sh -
```

バージョンを指定するときは、環境変数 `INSTALL_K3S_VERSION` に k3s のバージョンを渡す。

```console
$ curl -sfL https://get.k3s.io | INSTALL_K3S_VERSION=v1.37.2+k3s1 sh -
```

スクリプトは k3s を systemd（または openrc）のサービスとして登録して起動する。マシンが再起動したときや、プロセスが落ちたときは、自動で起動し直される。あわせて `kubectl`、`crictl`、`ctr`、`k3s-killall.sh`、`k3s-uninstall.sh` が `/usr/local/bin` に入り、kubeconfig が `/etc/rancher/k3s/k3s.yaml` に書かれる。

この手順は、サービスの登録に root と systemd が要るので、本書では実行していない。以降の出力は同じバージョンの k3s（v1.37.2+k3s1）のクラスターに接続して得たものである。

## `kubectl` から接続する

k3s が入れる `kubectl` は、`/etc/rancher/k3s/k3s.yaml` を既定で読む。`/etc/rancher/k3s/k3s.yaml` は root だけが読めるので、k3s の `kubectl` は `sudo` を付けて使う。

```console
$ sudo kubectl get nodes
```

自分で入れた `kubectl` や `helm` から接続するには、kubeconfig を自分のホームにコピーして、所有者を自分にする。`kubectl` は、既定で `~/.kube/config` を読む。

```console
$ mkdir -p ~/.kube
$ sudo cp /etc/rancher/k3s/k3s.yaml ~/.kube/config
$ sudo chown "$USER" ~/.kube/config
```

ほかのマシンから接続するときは、コピーした kubeconfig の `server` を、k3s のマシンのアドレス（たとえば `https://192.168.100.11:6443`）に書き換える。

kubeconfig の中身は `kubectl config view` で読める。証明書と鍵は、中身が省略されて表示される。

```console
$ kubectl config view
apiVersion: v1
clusters:
- cluster:
    certificate-authority-data: DATA+OMITTED
    server: https://127.0.0.1:6443
  name: default
contexts:
- context:
    cluster: default
    user: default
  name: default
current-context: default
kind: Config
users:
- name: default
  user:
    client-certificate-data: DATA+OMITTED
    client-key-data: DATA+OMITTED
```

接続先の `server` が `https://127.0.0.1:6443` で、クラスター、コンテキスト、ユーザーのすべてが `default` という名前になっている。これらの意味は[「`kubectl config`: kubeconfig とコンテキスト」](../manifest/kubeconfig.md)で説明する。

## 動いていることを確かめる

`kubectl get nodes` で、ノードが `Ready` になっていることを確かめる。

```console
$ kubectl get nodes
NAME    STATUS   ROLES           AGE   VERSION
node1   Ready    control-plane   51s   v1.37.2+k3s1
$ kubectl version
Client Version: v1.37.2
Kustomize Version: v5.8.1
Server Version: v1.37.2+k3s1
```

Server Version に付いている `+k3s1` は、k3s が Kubernetes のバージョンにつけるサフィックスである。Client Version と Server Version は、マイナーバージョンまで同じなので、組み合わせの範囲に収まっている。

## 最初から入っているもの

k3s はクラスターの基本の部品に加えて、DNS、Ingress、永続ボリュームなどのアドオンも、最初から入れる。

| 機能 | k3s が入れるもの | 本書で使う場所 |
|---|---|---|
| コンテナランタイム | containerd | — |
| Pod のネットワーク | flannel | [「動作環境」](requirements.md)のポート |
| クラスター内の DNS | CoreDNS | [「Service の DNS 名」](../network/dns.md) |
| Ingress | Traefik | [「Ingress: HTTP で外に公開する」](../network/ingress.md) |
| LoadBalancer の Service | ServiceLB | [「NodePort と LoadBalancer」](../network/exposure.md) |
| NetworkPolicy | kube-router | [「NetworkPolicy: Pod 同士の通信を絞る」](../network/policy.md) |
| 永続ボリューム | local-path-provisioner | [「PersistentVolumeClaim: 消えないストレージを使う」](../storage/pvc.md) |
| リソース使用量 | metrics-server | [「`kubectl autoscale`: 負荷に応じて Pod を増やす」](../scheduling/autoscale.md) |

Ingress と永続ボリュームの既定の仕組みは、次のように確かめられる。

```console
$ kubectl get ingressclass
NAME                CONTROLLER                      PARAMETERS   AGE
traefik (default)   traefik.io/ingress-controller   <none>       33s
$ kubectl get storageclass
NAME                   PROVISIONER             RECLAIMPOLICY   VOLUMEBINDINGMODE      ALLOWVOLUMEEXPANSION   AGE
local-path (default)   rancher.io/local-path   Delete          WaitForFirstConsumer   false                  50s
```

`(default)` が付いたものが指定を省略したときに使われる。

## 片付ける

インストールスクリプトで入れた k3s は、同時に作られたスクリプトで外せる。server のノードでは `k3s-uninstall.sh`、agent のノードでは `k3s-agent-uninstall.sh` を実行する。

```console
$ /usr/local/bin/k3s-uninstall.sh
```

アンインストールは、k3s が動かしている Pod をすべて止め、クラスターのデータベースと、local-path-provisioner が作った永続ボリュームのデータも消す。残したいデータがあるときは、先に取り出しておく。

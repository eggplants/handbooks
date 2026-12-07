# k3s の構成

k3s は Kubernetes を、`k3s` という 1 つの実行ファイルにまとめている。API サーバー、スケジューラー、コントローラー、kubelet、kube-proxy が、1 つのプロセスの中に入っていて、containerd も同梱されている。1 台のマシンで、1 つのコマンドを実行すれば、クラスターが動く。

```console
$ k3s --version
k3s version v1.37.2+k3s1 (f6973cb8)
go version go1.26.10
$ k3s --help | sed -n '/^COMMANDS/,/^GLOBAL/p'
COMMANDS:
   server           Run management server
   agent            Run node agent
   kubectl          Run kubectl
   crictl           Run crictl
   ctr              Run ctr
   token            Manage tokens
   etcd-snapshot    Manage etcd snapshots
   secrets-encrypt  Control secrets encryption and keys rotation
   certificate      Manage K3s certificates
   completion       Install shell completion script
   help, h          Shows a list of commands or help for one command

GLOBAL OPTIONS:
```

`k3s server` がコントロールプレーンとノードの両方の仕事を担い、`k3s agent` がノードの仕事だけを担う。`k3s kubectl`、`k3s crictl`、`k3s ctr` は、同梱された `kubectl`、コンテナランタイムを調べる `crictl`、containerd を直接操作する `ctr` を呼ぶ。

![k3s の server は、コントロールプレーンと、データストアと、ノードの仕事を担う。agent はノードの仕事だけを担い、server に接続する](../images/k3s-architecture.svg)

server と agent の違いは次のとおりである。

| | `k3s server` | `k3s agent` |
|---|---|---|
| コントロールプレーン | 動かす | 動かさない |
| データストア | 持つ | 持たない |
| kubelet、コンテナランタイム、Pod のネットワーク | 動かす | 動かす |
| 接続先 | クラスターの API サーバーとして待ち受ける | `--server` で指定した server に接続する |

server は既定ではノードとしても動くので、1 台でクラスターが完結する。agent が足されたノードは、server の 6443 番ポートに接続して、クラスターに参加する。

## データストア

クラスターの状態を保存するデータストアは、既定では SQLite である。k3s は SQLite を etcd の API として使えるように変換する kine を、プロセスの中に組み込んでいる。冗長化が要るときは、組み込みの etcd を使うこともできる（`--cluster-init`）。外部の MySQL、PostgreSQL、etcd を使う構成もある。SQLite のデータは server のノードの、`/var/lib/rancher/k3s/server/db` にある。

```console
$ sudo ls /var/lib/rancher/k3s/server/db
state.db
state.db-shm
state.db-wal
```

## 置き場所

k3s は状態と設定を、決まった場所に置く。

| 場所 | 内容 |
|---|---|
| `/etc/rancher/k3s/k3s.yaml` | 管理者の kubeconfig |
| `/etc/rancher/k3s/config.yaml` | k3s の設定ファイル（[「`config.yaml`: 起動オプションを設定ファイルに置く」](config.md)） |
| `/var/lib/rancher/k3s/server/manifests` | 自動で適用されるマニフェスト（[「マニフェストの自動適用と HelmChart」](manifests.md)） |
| `/var/lib/rancher/k3s/server/db` | SQLite のデータストア |
| `/var/lib/rancher/k3s/server/token` | server の、参加と暗号化に使うトークン |
| `/var/lib/rancher/k3s/storage` | local-path のボリュームのデータ |

```console
$ sudo ls /var/lib/rancher/k3s/server
agent-token
cred
db
etc
kine.sock
manifests
node-token
static
tls
token
```

コントロールプレーンの部品は Pod ではなく、`k3s` のプロセスの一部なので、`kubectl` から見えない。ログは systemd のサービスのログとして、`journalctl -u k3s` で読む（agent のノードでは `k3s-agent`）。

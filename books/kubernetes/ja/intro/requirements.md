# 動作環境

Kubernetes を試すとき、最初に迷うのは「どのマシンで何を動かすのか」である。手元の PC に入れる道具と、クラスターを動かすマシンに要る条件は別のものなので、分けて考える。

## 手元で動かす道具

`kubectl`、Helm の `helm`、Argo CD の `argocd` はサーバーに HTTPS で接続するクライアントで、Linux、macOS、Windows で動く。`kubectl` と `helm` は接続先を書いた kubeconfig に従って Kubernetes の API サーバーに接続する。`argocd` は `argocd login` で指定した Argo CD の API サーバー（`argocd-server`）に接続する。kubeconfig は[「`kubectl config`: kubeconfig とコンテキスト」](../manifest/kubeconfig.md)で説明する。

`kubectl` の実行ファイルは Linux（amd64、386、arm、arm64、s390x、ppc64le）、macOS（amd64、arm64）、Windows（amd64、386、arm64）向けに配布されている。

これらの道具には、組み合わせられるクラスターのバージョンに範囲がある。

| 道具 | 組み合わせられるクラスターのバージョン |
|---|---|
| `kubectl` | API サーバーの前後 1 マイナーバージョンまで。API サーバーが 1.37 なら、1.36、1.37、1.38 |
| Helm 4.3 | Kubernetes 1.34 から 1.37 |
| Argo CD 3.6 | Kubernetes 1.34 から 1.37 でテストされている |

Kubernetes は直近の三つのマイナーバージョンについて、リリースブランチを保守している。サポートが終わったバージョンには、修正が提供されなくなる。

## k3s を動かすマシン

k3s は Linux で動く。対応する CPU は x86_64、armhf、arm64 である。macOS や Windows でクラスターを動かすときは、Linux の仮想マシンの中で動かす。

最小のハードウェア要件は、server ノードが 2 コアと 2 GB のメモリ、agent ノードが 1 コアと 512 MB のメモリである。server はコントロールプレーンを動かすノードで、agent はコンテナだけを動かすノードである。本書の server（`node1`）は Pod も動かしている。

ノード同士の通信には次のポートを開けておく。

| ポート | 通信の向き | 用途 |
|---|---|---|
| TCP 6443 | agent から server | Kubernetes の API サーバー |
| UDP 8472 | ノード同士 | Pod のネットワーク（flannel の VXLAN） |
| TCP 10250 | ノード同士 | kubelet の API。API サーバーと metrics-server が接続する（`kubectl logs` や `kubectl top` の通信が通る） |
| TCP 2379 と 2380 | server 同士 | 組み込みの etcd で冗長化するときだけ |

Ubuntu や Debian の ufw、RHEL 系の firewalld のようなファイアウォールは、無効にすることが k3s のドキュメントで勧められている。有効のまま使うなら、上のポートに加えて、Pod の通信（既定では 10.42.0.0/16）と Service の通信（既定では 10.43.0.0/16）も通す必要がある。

ノード名は既定ではホスト名になり、クラスターの中で重複できない。同じホスト名のマシンを複数使うときは、ノード名を `K3S_NODE_NAME` で指定するか、`--with-node-id` を付けて起動する。

## 本書の実行例の環境

本書の実行例は `node1`（server、IP アドレスは 192.168.100.11）の 1 ノードのクラスターで動かしている。ノードが複数必要な章では、`node2`（agent、192.168.100.12）を加えて動かしていて、その章の冒頭に書いてある。

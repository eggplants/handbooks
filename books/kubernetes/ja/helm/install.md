# Helm の導入

Helm は `kubectl` と同じように、手元の PC で動くクライアントである。クラスターの側に、専用の部品は要らない。接続先は `kubectl` と同じ kubeconfig から読む。入れる前に、クラスターのバージョンとの組み合わせ（[「動作環境」](../intro/requirements.md)）を確かめておく。

## Homebrew

```console
$ brew install helm
```

## `mise`

```console
$ mise use --global helm@4.3.2
```

## 公式のバイナリ

Linux では `get.helm.sh` から、実行ファイルを含む tarball を取ってくる。バージョンと CPU はファイル名に入っている。ダウンロードしたら、同じ場所のチェックサムで確かめる。

```console
$ curl -fsSLO https://get.helm.sh/helm-v4.3.2-linux-amd64.tar.gz
$ curl -fsSL https://get.helm.sh/helm-v4.3.2-linux-amd64.tar.gz.sha256sum | sha256sum --check
helm-v4.3.2-linux-amd64.tar.gz: OK
$ tar -xzf helm-v4.3.2-linux-amd64.tar.gz
$ install -D -m 0755 linux-amd64/helm ~/.local/bin/helm
$ ~/.local/bin/helm version
version.BuildInfo{Version:"v4.3.2", GitCommit:"8346aaa55e7161f7c547212d0a87f01367976727", GitTreeState:"clean", GoVersion:"go1.27.4", KubeClientVersion:"v1.37"}
```

`sha256sum --check` が `OK` を出したことを確かめてから、実行ファイルを `PATH` の通ったディレクトリに置く。

公式のインストールスクリプトで、最新の Helm 4 を入れる方法もある。スクリプトは CPU とバージョンを調べて、同じ手順で入れる。

```console
$ curl -fsSL -o get_helm.sh https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-4
$ chmod 700 get_helm.sh
$ ./get_helm.sh
```

## ほかのパッケージマネージャー

| 方法 | コマンド |
|---|---|
| apt | Helm のリポジトリを登録して `sudo apt-get install helm` |
| Scoop | `scoop install helm` |
| winget | `winget install Helm.Helm` |
| Chocolatey | `choco install kubernetes-helm` |

## 入ったことの確かめ方

```console
$ helm version
version.BuildInfo{Version:"v4.3.2", GitCommit:"8346aaa55e7161f7c547212d0a87f01367976727", GitTreeState:"clean", GoVersion:"go1.27.4", KubeClientVersion:"v1.37"}
```

`KubeClientVersion` は、この Helm が組み込んでいる Kubernetes のクライアントのバージョンである。Helm 4.3 は Kubernetes 1.34 から 1.37 のクラスターと組み合わせられる。

Helm が使うディレクトリと、接続の設定は、`helm env` で確かめられる。

```console
$ helm env | grep -E 'HELM_(CACHE|CONFIG|DATA)_HOME|KUBECONTEXT|NAMESPACE'
HELM_CACHE_HOME="/home/alice/.cache/helm"
HELM_CONFIG_HOME="/home/alice/.config/helm"
HELM_DATA_HOME="/home/alice/.local/share/helm"
HELM_KUBECONTEXT=""
HELM_NAMESPACE="default"
```

チャートのリポジトリの一覧は設定のディレクトリに、ダウンロードしたチャートはキャッシュのディレクトリに置かれる。接続先のクラスターは `KUBECONFIG` と、`--kube-context` で選ぶ。名前空間は `-n`（`--namespace`）である。

## シェルの補完

`helm completion` が、補完のスクリプトを出力する。

```bash
# ~/.bashrc に書く
source <(helm completion bash)
```

```zsh
# ~/.zshrc に書く
source <(helm completion zsh)
```

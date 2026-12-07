# 環境変数と設定ファイル

## `kubectl`

| 名前 | 内容 |
|---|---|
| `KUBECONFIG` | 読む kubeconfig のファイル。複数あるときは、Linux と macOS ではコロン、Windows ではセミコロンで区切る。既定は `~/.kube/config`（[「`kubectl config`: kubeconfig とコンテキスト」](../manifest/kubeconfig.md)） |
| `KUBERC` | `kuberc`（`kubectl` の使い勝手の設定）のファイル。既定は `~/.kube/kuberc` |
| `KUBE_EDITOR`、`EDITOR` | `kubectl edit` などで開くエディター。`KUBE_EDITOR` が優先される |
| `KUBECTL_EXTERNAL_DIFF` | `kubectl diff` が、差分を出すために使う外部のコマンド |
| `KUBECACHEDIR` | API の情報のキャッシュを置くディレクトリ |

| ファイル | 内容 |
|---|---|
| `~/.kube/config` | kubeconfig |
| `~/.kube/kuberc` | `kuberc` |
| `~/.kube/cache` | API の情報のキャッシュ |

## Helm

`helm env` が、現在の値を一覧する（[「Helm の導入」](../helm/install.md)）。

| 名前 | 内容 |
|---|---|
| `HELM_CACHE_HOME` | キャッシュを置くディレクトリ |
| `HELM_CONFIG_HOME` | 設定（リポジトリの一覧など）を置くディレクトリ |
| `HELM_DATA_HOME` | データ（プラグインなど）を置くディレクトリ |
| `HELM_NAMESPACE` | 既定の名前空間 |
| `HELM_KUBECONTEXT` | 使う kubeconfig のコンテキスト |
| `HELM_DRIVER` | リリースの記録を保存する方法。`secret`（既定）、`configmap`、`memory`、`sql` |
| `HELM_MAX_HISTORY` | 残すリリースの履歴の数 |
| `HELM_DEBUG` | デバッグの出力を有効にする |
| `HELM_REGISTRY_CONFIG` | OCI レジストリの認証情報のファイル |
| `HELM_REPOSITORY_CONFIG` | リポジトリの一覧のファイル |
| `HELM_REPOSITORY_CACHE` | リポジトリの索引のキャッシュを置くディレクトリ |

## k3s

`k3s server --help` に、各オプションに対応する環境変数が出る。主なものを示す。設定ファイルでは環境変数ではなく、オプションの名前をキーに使う（[「`config.yaml`: 起動オプションを設定ファイルに置く」](../k3s/config.md)）。

| 名前 | 対応するオプション | 内容 |
|---|---|---|
| `K3S_TOKEN` | `--token` | クラスターに参加するための共有の秘密 |
| `K3S_URL` | `--server` | agent が接続する server の URL |
| `K3S_NODE_NAME` | `--node-name` | ノードの名前 |
| `K3S_KUBECONFIG_MODE` | `--write-kubeconfig-mode` | kubeconfig のファイルの権限 |
| `K3S_DATA_DIR` | `--data-dir` | データを置くディレクトリ |
| `K3S_CONFIG_FILE` | `--config` | 設定ファイルの場所 |
| `K3S_CLUSTER_INIT` | `--cluster-init` | 組み込みの etcd で、新しいクラスターを作る |
| `K3S_DATASTORE_ENDPOINT` | `--datastore-endpoint` | 外部のデータストアの接続先 |

インストールスクリプトは `INSTALL_K3S_VERSION`（バージョン）、`INSTALL_K3S_CHANNEL`（リリースのチャンネル）、`INSTALL_K3S_EXEC`（k3s に渡す引数）を受け取る。

| ファイル | 内容 |
|---|---|
| `/etc/rancher/k3s/config.yaml` | 設定ファイル |
| `/etc/rancher/k3s/config.yaml.d/*.yaml` | 設定ファイルの追加分 |
| `/etc/rancher/k3s/k3s.yaml` | 管理者の kubeconfig |
| `/var/lib/rancher/k3s/server/manifests` | 自動で適用されるマニフェスト |
| `/var/lib/rancher/k3s/server/node-token` | agent が参加するときの、トークン |

## Argo CD

| 名前 | 内容 |
|---|---|
| `ARGOCD_SERVER` | `argocd` コマンドの接続先のサーバー（`https://` なし）。`--server` の代わり |
| `ARGOCD_AUTH_TOKEN` | 認証に使うトークン |
| `ARGOCD_OPTS` | すべての `argocd` コマンドに足す、オプション（`--grpc-web` など） |
| `ARGOCD_CONFIG_DIR` | `argocd` コマンドの設定（ログイン情報）を置くディレクトリ。既定は `~/.config/argocd` |

Argo CD の主な設定は `argocd` 名前空間の ConfigMap `argocd-cm`（Git のリポジトリを確かめる間隔の `timeout.reconciliation` など）にある。

# Argo CD の導入

Argo CD はクラスターの中に入れるサーバーと、手元から操作する `argocd` コマンドからなる。クラスターには Kubernetes のマニフェストで入れる。

## クラスターに入れる

公式が配布している、マニフェストのファイルを、専用の名前空間 `argocd` に反映する。バージョンを固定するために、URL に Git のタグ（`v3.6.3`）を使う。

```console
$ kubectl create namespace argocd
namespace/argocd created
$ kubectl apply -n argocd --server-side --force-conflicts -f https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.3/manifests/install.yaml | tail -n 5
networkpolicy.networking.k8s.io/argocd-dex-server-network-policy serverside-applied
networkpolicy.networking.k8s.io/argocd-notifications-controller-network-policy serverside-applied
networkpolicy.networking.k8s.io/argocd-redis-network-policy serverside-applied
networkpolicy.networking.k8s.io/argocd-repo-server-network-policy serverside-applied
networkpolicy.networking.k8s.io/argocd-server-network-policy serverside-applied
```

`--server-side` は必須である。Argo CD の CRD のうち、ApplicationSet のものは、`kubectl apply` が作るアノテーションの上限（262144 バイト）を超える大きさなので、サーバーサイド適用でなければ、反映できない（[「`kubectl apply` / `kubectl diff`: 宣言した状態を反映する」](../manifest/apply.md)）。`--force-conflicts` は、ほかの管理者が持つフィールドと衝突したときに、上書きして進めるための指定で、公式の手順に含まれている。

`install.yaml` は、通常のインストール用で、Argo CD が動いているクラスターに、アプリケーションを入れる構成である。ほかに、特権の少ない `namespace-install.yaml`、高可用性の構成の `ha/install.yaml` などがある。

入った部品を確かめる。

```console
$ kubectl get pods --namespace argocd
NAME                                                READY   STATUS    RESTARTS   AGE
argocd-application-controller-0                     1/1     Running   0          46s
argocd-applicationset-controller-56846db5fb-kjck4   1/1     Running   0          46s
argocd-dex-server-5fd759dd9-pkcxs                   1/1     Running   0          46s
argocd-notifications-controller-84cb67fc5d-kg7ds    1/1     Running   0          46s
argocd-redis-86d4d669f7-gj5pc                       1/1     Running   0          46s
argocd-repo-server-966c64566-vpm49                  1/1     Running   0          46s
argocd-server-677c666df4-tzg4d                      1/1     Running   0          46s
```

| Pod | 役割 |
|---|---|
| `argocd-server` | API サーバーと、Web UI。`argocd` コマンドも、ここに接続する |
| `argocd-repo-server` | Git のリポジトリを取得して、マニフェストを作る（Helm や Kustomize の展開もここで行う） |
| `argocd-application-controller` | Application の状態を、クラスターと見比べて、同期する |
| `argocd-applicationset-controller` | ApplicationSet から、Application を作る |
| `argocd-redis` | キャッシュ |
| `argocd-dex-server` | 外部のアカウントでログインするための、認証の仲立ち |
| `argocd-notifications-controller` | Application の状態の変化を、通知する |

Argo CD が足したリソースの種類は、`kubectl api-resources` で確かめられる。

```console
$ kubectl api-resources --api-group=argoproj.io
NAME              SHORTNAMES         APIVERSION             NAMESPACED   KIND
applications      app,apps           argoproj.io/v1alpha1   true         Application
applicationsets   appset,appsets     argoproj.io/v1alpha1   true         ApplicationSet
appprojects       appproj,appprojs   argoproj.io/v1alpha1   true         AppProject
```

## `argocd` コマンドを入れる

`argocd` コマンドは Argo CD のサーバーに接続して、Application を操作する。Homebrew には `argocd` の formula があり、`mise` でもバージョンを指定して入れられる。

```console
$ brew install argocd
$ mise use --global argocd@3.6.3
```

Linux では GitHub のリリースから、実行ファイルを取得する。チェックサムはリリースの `cli_checksums.txt` にある。

```console
$ curl -fsSL -o argocd https://github.com/argoproj/argo-cd/releases/download/v3.6.3/argocd-linux-amd64
$ curl -fsSL https://github.com/argoproj/argo-cd/releases/download/v3.6.3/cli_checksums.txt | grep 'argocd-linux-amd64$' | awk '{print $1 "  argocd"}' | sha256sum --check
argocd: OK
$ install -D -m 0755 argocd ~/.local/bin/argocd
$ ~/.local/bin/argocd version --client --short
argocd: v3.6.3+b4accc4
```

## ログインする

`argocd-server` は、クラスターの外には公開されていない。手元から接続するには、`kubectl port-forward` で、手元のポートに転送する。`kubectl port-forward` は、実行しているあいだ、端末を使い続ける。以降の操作は別の端末で行う。

```console
$ kubectl port-forward svc/argocd-server -n argocd 8085:443
Forwarding from 127.0.0.1:8085 -> 8080
Forwarding from [::1]:8085 -> 8080
```

Argo CD は入れたときに、`admin` ユーザーの初期パスワードを作って、`argocd` 名前空間の Secret `argocd-initial-admin-secret` に保存する。`argocd admin initial-password` で読める。このパスワードで、ログインする。サーバーの証明書は自己署名なので、`--insecure` を付けて、検証を省く。

```console
$ argocd login localhost:8085 --username admin --password "$(argocd admin initial-password -n argocd | head -n 1)" --insecure
'admin:login' logged in successfully
Context 'localhost:8085' updated
$ argocd version --short
argocd: v3.6.3+b4accc4
argocd-server: v3.6.3
```

ログインの情報は `~/.config/argocd/config` に保存されて、以降の `argocd` コマンドで使われる。初期のパスワードは最初のログインだけに使う。`argocd account update-password` で変えたあと、`argocd-initial-admin-secret` を、`kubectl delete` で消す。

Web UI は port-forward した <https://localhost:8085> で開く。同じ `admin` ユーザーでログインして、Application の状態を、図で見られる。

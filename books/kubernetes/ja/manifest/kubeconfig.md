# `kubectl config`: kubeconfig とコンテキスト

`kubectl` は、どのクラスターに、誰として接続するのかを、どこで知るのか。答えは kubeconfig というファイルである。開発用の k3s と、検証用のクラスターと、本番のクラスターのように、接続先が複数あるとき、この設定が切り替えの単位になる。

## kubeconfig の構成

kubeconfig は YAML のファイルで、既定では `~/.kube/config` にある。中身は三つの一覧と、現在使うものの名前である。

![コンテキストが、クラスターとユーザーと名前空間を組み合わせる](../images/kubeconfig.svg)

| キー | 内容 |
|---|---|
| `clusters` | 接続先の API サーバーの URL と、サーバー証明書を検証する CA の情報 |
| `users` | 認証の情報。クライアント証明書と鍵、トークン、認証用のコマンドなど |
| `contexts` | クラスターとユーザー（と、既定の名前空間）を組み合わせたものに付ける名前 |
| `current-context` | いま使うコンテキストの名前 |

k3s が作る kubeconfig は、クラスター、ユーザー、コンテキストのすべてが `default` という名前で、1 組だけ入っている。`kubectl config get-contexts` で、コンテキストの一覧を見られる。`*` が付いているのが、いま使っているコンテキストである。

```console
$ kubectl config get-contexts
CURRENT   NAME      CLUSTER   AUTHINFO   NAMESPACE
*         default   default   default
```

## 接続先を増やす

別のクラスターへの接続を、新しい kubeconfig のファイルとして作る。`kubectl config` に `--kubeconfig` でファイルを指定すると、そのファイルに書き込む。ここでは、`staging.example.com` にある staging クラスターへ、`alice` というユーザーのトークンで接続する設定を作る。`example.com` は例のために予約された名前なので、このクラスターは実在しない。

```console
$ kubectl config --kubeconfig=$HOME/.kube/config-staging set-cluster staging --server=https://staging.example.com:6443
Cluster "staging" set.
$ kubectl config --kubeconfig=$HOME/.kube/config-staging set-credentials alice --token=alice-token
User "alice" set.
$ kubectl config --kubeconfig=$HOME/.kube/config-staging set-context staging --cluster=staging --user=alice --namespace=web
Context "staging" created.
```

`set-cluster` と `set-credentials` が、クラスターとユーザーを登録し、`set-context` が、その二つと既定の名前空間を、`staging` というコンテキストにまとめている。

## 複数のファイルを合わせる

`kubectl` が読む kubeconfig は次の順番で決まる。

1. `--kubeconfig` で指定したファイル
2. 環境変数 `KUBECONFIG` に書いたファイル。複数あるときは、Linux と macOS ではコロン、Windows ではセミコロンで区切る。複数あれば、中身を合わせて、一つの設定として読む
3. `~/.kube/config`

`KUBECONFIG` に 2 つのファイルを並べて、コンテキストを見る。

```console
$ KUBECONFIG=$HOME/.kube/config:$HOME/.kube/config-staging kubectl config get-contexts
CURRENT   NAME      CLUSTER   AUTHINFO   NAMESPACE
*         default   default   default
          staging   staging   alice      web
```

`default` と `staging` の両方が見える。毎回 `KUBECONFIG` を指定するのは面倒なので、シェルの設定ファイルに `export KUBECONFIG=...` を書いておく。ファイルを一つにまとめたいときは、`kubectl config view --flatten` で、合わせた内容を出力できる。

## コンテキストを切り替える

いま使うコンテキストを変えるのは、`kubectl config use-context` である。

```console
$ export KUBECONFIG=$HOME/.kube/config:$HOME/.kube/config-staging
$ kubectl config use-context staging
Switched to context "staging".
$ kubectl config current-context
staging
```

`use-context` は、`current-context` を、kubeconfig のファイルに書き込む。複数のファイルを合わせているときは、`KUBECONFIG` に並べたうちの最初のファイルが書き換えられる。

`kubectl` の 1 回の実行だけ、別のコンテキストを使うなら、`--context` を付ける。ファイルは書き換わらない。接続先に届かないと、クライアントの側で失敗する。ここでは、`staging.example.com` が実在しないので、名前を引けずに失敗する（`no such host`）。

```console
$ kubectl config use-context default
Switched to context "default".
$ kubectl --context staging --request-timeout=5s get nodes 2>&1 | tail -n 1
Unable to connect to the server: dial tcp: lookup staging.example.com on 127.0.0.53:53: no such host
```

`--request-timeout` は、応答を待つ時間の上限である。名前を引けないときは、待たずに失敗する。同じ内容の `E` で始まるログが先に数行出るので、最後の 1 行だけを示した。

コンテキストの中の名前空間は `kubectl config set-context` で変える。`--current` は、いまのコンテキストを指す。

```console
$ kubectl config set-context --current --namespace=kube-system
Context "default" modified.
$ kubectl get pods
NAME                                      READY   STATUS      RESTARTS        AGE
coredns-577d995dff-88n5h                  1/1     Running     0               4m7s
helm-install-gateway-api-crd-79wmj        0/1     Completed   0               4m7s
helm-install-traefik-crd-tlhlp            0/1     Completed   0               4m7s
helm-install-traefik-xrql7                0/1     Completed   1 (3m57s ago)   4m7s
local-path-provisioner-56c6584955-t8ck5   1/1     Running     0               4m7s
metrics-server-778c4649b4-6zdkj           1/1     Running     0               4m7s
svclb-traefik-0468dc76-4vt8n              2/2     Running     0               3m55s
traefik-68df944ff7-lkx5q                  1/1     Running     0               3m55s
$ kubectl config set-context --current --namespace=default
Context "default" modified.
```

`kubectl config view --minify` は、いま使っているコンテキストに関係する部分だけを出力する。認証の情報のうち、トークンは `REDACTED` で隠される。

```console
$ kubectl config view --minify --context staging
apiVersion: v1
clusters:
- cluster:
    server: https://staging.example.com:6443
  name: staging
contexts:
- context:
    cluster: staging
    namespace: web
    user: alice
  name: staging
current-context: staging
kind: Config
users:
- name: alice
  user:
    token: REDACTED
```

## `kuberc`: `kubectl` の使い勝手を決める

kubeconfig が接続先を決めるのに対して、`kuberc` は、`kubectl` の使い勝手を決めるファイルである。`~/.kube/kuberc` に書き、`kubectl` のコマンドの別名と、オプションの既定値を決められる。接続先やパスワードは含まない。`kuberc` は、Kubernetes 1.34 から、ベータの機能である。

別名は `kubectl` のサブコマンドに、引数とオプションをあらかじめ付けた形で登録する。次の設定は `kubectl gp` で `kubectl get pods -o wide` を実行する別名を作り、`kubectl delete` に確認を求めるオプション `--interactive` を、既定で付ける。

```yaml
apiVersion: kubectl.config.k8s.io/v1beta1
kind: Preference
aliases:
  - name: gp
    command: get
    prependArgs:
      - pods
    options:
      - name: output
        default: wide
defaults:
  - command: delete
    options:
      - name: interactive
        default: "true"
```

```console
$ cp kuberc-sample.yaml ~/.kube/kuberc
$ kubectl run web --image=nginx:1.29
pod/web created
$ kubectl gp
NAME   READY   STATUS    RESTARTS   AGE   IP           NODE    NOMINATED NODE   READINESS GATES
web    1/1     Running   0          1s    10.42.0.58   node1   <none>           <none>
$ echo n | kubectl delete pod web
You are about to delete the following 1 resource(s):
pod/web
Do you want to continue? (y/N): deletion is cancelled
```

`kubectl gp` で、`kubectl get pods -o wide` と同じ出力が得られた。`kubectl delete` は、`--interactive` が既定で有効になったため、削除する前に確認を求めた。`kubectl kuberc view` で現在の設定を読み、`kubectl kuberc set` でコマンドから設定を変えられる。別名は組み込みのコマンドと同じ名前にはできない。試したあとは、`~/.kube/kuberc` を削除しておく。

```console
$ kubectl kuberc view | head -n 8
aliases:
- command: get
  name: gp
  options:
  - default: wide
    name: output
  prependArgs:
  - pods
```

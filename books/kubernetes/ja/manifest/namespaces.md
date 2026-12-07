# 名前空間

一つのクラスターを、複数のチームや、開発と本番のような複数の環境で使うと、リソースの名前がぶつかる。誰かの `web` を、自分の `web` と取り違えて消してしまう事故も起きる。名前空間はクラスターの中のリソースを論理的に区切る仕組みである。Pod や Service、Deployment のような多くのリソースは、いずれか一つの名前空間に属し、同じ種類のリソースは、同じ名前空間の中で、名前が重複できない。

## 最初からある名前空間

クラスターには、最初から四つの名前空間がある。

```console
$ kubectl get namespaces
NAME              STATUS   AGE
default           Active   3m36s
kube-node-lease   Active   3m36s
kube-public       Active   3m36s
kube-system       Active   3m36s
```

| 名前空間 | 用途 |
|---|---|
| `default` | 名前空間を指定しないときに使われる |
| `kube-system` | Kubernetes や k3s が自分で動かす部品（DNS、Ingress、metrics-server など）が置かれる |
| `kube-public` | 認証なしのクライアントも含めて、全員が読める情報のために予約されている |
| `kube-node-lease` | ノードが生きていることを知らせる Lease を置く |

## `-n` / `--namespace`: 名前空間を指定する

`kubectl` の操作は既定では `default` に対して行われる。ほかの名前空間を使うには、`-n` に名前を渡す。名前空間は `kubectl create namespace` で作る。

```console
$ kubectl create namespace dev
namespace/dev created
$ kubectl create namespace staging
namespace/staging created
```

同じ名前の Deployment を、二つの名前空間に作る。

```console
$ kubectl create deployment web --image=nginx:1.29 -n dev
deployment.apps/web created
$ kubectl create deployment web --image=nginx:1.29 -n staging
deployment.apps/web created
$ kubectl get pods -n dev
NAME                   READY   STATUS    RESTARTS   AGE
web-689b9bdbdd-wj7bg   1/1     Running   0          1s
$ kubectl get pods
No resources found in default namespace.
```

`-n dev` を付けた一覧には `dev` の Pod が出る。付けない一覧は `default` の Pod を見るので、何も出ない。すべての名前空間をまとめて見るには、`-A`（`--all-namespaces`）を付ける。

```console
$ kubectl get pods -A --no-headers | grep web
dev           web-689b9bdbdd-wj7bg                      1/1   Running     0               1s
staging       web-689b9bdbdd-f9swf                      1/1   Running     0               1s
```

マニフェストでは `metadata.namespace` に名前空間を書ける。マニフェストに書いた名前空間と、`-n` で渡した名前空間が違うときは、エラーになる。取り違えて、別の名前空間に作ってしまう事故を防げる。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
  namespace: dev
spec:
  containers:
    - name: nginx
      image: nginx:1.29
```

```console
$ kubectl apply -f web-pod.yaml -n staging
error: the namespace from the provided object "dev" does not match the namespace "staging". You must pass '--namespace=dev' to perform this operation.
$ kubectl apply -f web-pod.yaml
pod/web created
```

## 名前空間をまたいで呼ぶ

Service の名前だけで呼べるのは、同じ名前空間の Pod からである。別の名前空間の Service は `Service の名前.名前空間` の形で呼ぶ。`dev` に Service を作り、`default` の Pod から呼んでみる。

```console
$ kubectl expose deployment web --port=80 -n dev
service/web exposed
$ kubectl run client --rm -i --restart=Never --image=curlimages/curl -- curl -sSI http://web
All commands and output from this session will be recorded in container logs, including credentials and sensitive information passed through the command prompt.
If you don't see a command prompt, try pressing enter.
curl: (6) Could not resolve host: web
pod "client" deleted from default namespace
pod default/client terminated (Error)
$ kubectl run client --rm -i --restart=Never --image=curlimages/curl -- curl -sI http://web.dev
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:09:58 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes

All commands and output from this session will be recorded in container logs, including credentials and sensitive information passed through the command prompt.
If you don't see a command prompt, try pressing enter.
pod "client" deleted from default namespace
```

`web` だけでは、`default` に `web` という Service がないので、名前が引けない。`web.dev` なら届く。名前空間は名前を区切る単位で、ネットワークを分けるものではない（権限の区切りは[「アクセス制御」](../rbac/README.md)で説明する）。既定では別の名前空間の Pod からも届く。Pod 同士の通信を絞る方法は、[「NetworkPolicy: Pod 同士の通信を絞る」](../network/policy.md)で説明する。

## 既定の名前空間を変える

毎回 `-n dev` を付けるのが面倒なときは、使っているコンテキストの既定の名前空間を変える。

```console
$ kubectl config set-context --current --namespace=dev
Context "default" modified.
$ kubectl get pods
NAME                   READY   STATUS    RESTARTS   AGE
web                    1/1     Running   0          6s
web-689b9bdbdd-wj7bg   1/1     Running   0          7s
```

この設定は kubeconfig に保存されるので、次に `kubectl` を実行するときにも有効である。コンテキストは[「`kubectl config`: kubeconfig とコンテキスト」](kubeconfig.md)で説明する。既定の名前空間を変えたことを忘れると、別の名前空間の操作をしてしまうので、現在の名前空間は定期的に確かめる。

```console
$ kubectl config view --minify --output 'jsonpath={..namespace}'
dev
```

## 名前空間を消す

名前空間を消すと、その中のリソースも、すべて消える。`dev` は、いまの既定の名前空間なので、先に `default` に戻してから消す。

```console
$ kubectl config set-context --current --namespace=default
Context "default" modified.
$ kubectl delete namespace dev staging
namespace "dev" deleted
namespace "staging" deleted
$ kubectl get namespaces
NAME              STATUS   AGE
default           Active   3m54s
kube-node-lease   Active   3m54s
kube-public       Active   3m54s
kube-system       Active   3m54s
```

名前空間に属さないリソースもある。ノード、名前空間そのもの、PersistentVolume などである。これらはどの名前空間にも作られず、`-n` も無視される。名前空間に属するかどうかは、`kubectl api-resources` の `NAMESPACED` の列で確かめられる。[「`kubectl explain` / `kubectl api-resources`: 書き方を調べる」](explain.md)を参照する。

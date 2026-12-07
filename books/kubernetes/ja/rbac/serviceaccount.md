# ServiceAccount と Role: Pod に権限を与える

Pod の中で動くアプリケーションが、クラスターの API を呼ぶことがある。たとえば、同じ名前空間の Pod の一覧を読むツール。そのとき API サーバーに、そのアプリケーションが誰なのかを伝える方法が、ServiceAccount である。

## ServiceAccount

ServiceAccount は Pod に割り当てる、API 用のアカウントである。名前空間ごとに作られ、Pod は `spec.serviceAccountName` で、使うものを選ぶ。省略すると、名前空間にある `default` の ServiceAccount が使われる。

kubelet は Pod を起動するときに、ServiceAccount のトークンを、期限付きで作り、Pod の中の `/var/run/secrets/kubernetes.io/serviceaccount/` にマウントする。アプリケーションはこのトークンを `Authorization` ヘッダーに付けて、API サーバーを呼ぶ。API サーバーはリクエストを `system:serviceaccount:名前空間:名前` のユーザーからのものとみなす。

`default` の ServiceAccount には、リソースを読み書きする権限が、最初は何もない。必要な権限は Role で書き、RoleBinding で結び付ける。

## Role と RoleBinding を作る

`default` 名前空間の Pod を、一覧できて、読めるだけの権限を作る。ServiceAccount は `reader`、Role は `pod-reader` とする。

```console
$ kubectl create serviceaccount reader
serviceaccount/reader created
$ kubectl create role pod-reader --verb=get,list --resource=pods
role.rbac.authorization.k8s.io/pod-reader created
$ kubectl create rolebinding reader-pods --role=pod-reader --serviceaccount=default:reader
rolebinding.rbac.authorization.k8s.io/reader-pods created
```

`--verb` は許す操作、`--resource` は対象のリソースである。マニフェストで書くと、次の形になる。

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: pod-reader
rules:
  - apiGroups: [""]
    resources: [pods]
    verbs: [get, list]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: reader-pods
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: pod-reader
subjects:
  - kind: ServiceAccount
    name: reader
    namespace: default
```

`apiGroups` の空の文字列はグループを持たないコアのリソース（Pod、Service など）を表す。Deployment なら `apps` である。`verbs` には、`get`、`list`、`watch`、`create`、`update`、`patch`、`delete` などが入る。

## Pod の中から API を呼ぶ

`reader` の ServiceAccount を使う Pod を動かし、その中から API を呼ぶ。API サーバーはクラスターの中では `kubernetes.default.svc` で呼べる。トークンと、API サーバーの証明書を検証するための `ca.crt` は、マウントされたディレクトリにある。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: api-client
spec:
  serviceAccountName: reader
  containers:
    - name: app
      image: curlimages/curl
      args: [sleep, "3600"]
```

```console
$ kubectl apply -f api-pod.yaml
pod/api-client created
$ kubectl exec api-client -- ls /var/run/secrets/kubernetes.io/serviceaccount
ca.crt
namespace
token
```

Pod の一覧を取得する。HTTP のステータスコードだけを表示する。

```console
$ kubectl exec api-client -- sh -c 'curl -s -o /dev/null -w "%{http_code}\n" --cacert /var/run/secrets/kubernetes.io/serviceaccount/ca.crt -H "Authorization: Bearer $(cat /var/run/secrets/kubernetes.io/serviceaccount/token)" https://kubernetes.default.svc/api/v1/namespaces/default/pods'
200
```

200 が返った。許していない Secret の一覧を取得すると、どうなるか。

```console
$ kubectl exec api-client -- sh -c 'curl -s --cacert /var/run/secrets/kubernetes.io/serviceaccount/ca.crt -H "Authorization: Bearer $(cat /var/run/secrets/kubernetes.io/serviceaccount/token)" https://kubernetes.default.svc/api/v1/namespaces/default/secrets'
{
  "kind": "Status",
  "apiVersion": "v1",
  "metadata": {},
  "status": "Failure",
  "message": "secrets is forbidden: User \"system:serviceaccount:default:reader\" cannot list resource \"secrets\" in API group \"\" in the namespace \"default\"",
  "reason": "Forbidden",
  "details": {
    "kind": "secrets"
  },
  "code": 403
}
```

`403 Forbidden` で、メッセージに、誰がどのリソースに、何をしようとして断られたかが書かれている。RBAC に権限を追加していくときは、このメッセージから、操作（`list`）、リソース（`secrets`）、名前空間、主体が分かる。操作とリソースは Role の `rules` に、主体は RoleBinding の `subjects` に対応する。追加する前に、その操作が本当に必要かを確かめる。

## 権限を絞る

API を呼ぶ必要のない Pod には、トークンのマウントも要らない。`automountServiceAccountToken: false` を Pod か ServiceAccount に書くと、トークンがマウントされなくなる。

```yaml
spec:
  automountServiceAccountToken: false
```

Role は 1 つの名前空間の中だけで有効である。複数の名前空間で、同じ権限を使いたいときは、ClusterRole を書いて、名前空間ごとに RoleBinding で結び付ける。クラスターに最初からある `view` のような ClusterRole も、同じ方法で使える。

```console
$ kubectl create namespace dev
namespace/dev created
$ kubectl create rolebinding reader-view --clusterrole=view --serviceaccount=default:reader --namespace=dev
rolebinding.rbac.authorization.k8s.io/reader-view created
```

`reader` は、`dev` の中でだけ `view` の権限を持つ。`default` や、ほかの名前空間では、持たない。

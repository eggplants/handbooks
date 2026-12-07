# `kubectl auth can-i`: 権限を確かめる

Role を書いたあとで、思ったとおりの権限になっているのかを確かめたい。権限が足りないと言われたときに、どの権限が要るのかを知りたい。Pod を動かして、API を呼ぶのは手間がかかる。`kubectl auth can-i` は、API サーバーに、ある操作が許されるかどうかを直接尋ねる。

## `kubectl auth can-i`: 許されるかを尋ねる

`kubectl auth can-i 操作 リソース` の形で、自分の権限を調べる。答えは `yes` か `no` である。

```console
$ kubectl auth can-i create deployments
yes
$ kubectl auth can-i delete nodes
Warning: resource 'nodes' is not namespace scoped

yes
```

k3s の管理者の kubeconfig は、すべてを許されているので、どちらも `yes` になる。ノードのように、名前空間に属さないリソースを調べると、名前空間が関係しないという警告が出る。名前空間を指定して調べるには `-n` を付ける。

## `--as`: ほかのユーザーとして尋ねる

`--as` に、ユーザーや ServiceAccount の名前を渡すと、その相手の権限を調べられる。ServiceAccount は `system:serviceaccount:名前空間:名前` の形で書く。前のページと同じ `reader` を作る。

```console
$ kubectl create serviceaccount reader
serviceaccount/reader created
$ kubectl create role pod-reader --verb=get,list --resource=pods
role.rbac.authorization.k8s.io/pod-reader created
$ kubectl create rolebinding reader-pods --role=pod-reader --serviceaccount=default:reader
rolebinding.rbac.authorization.k8s.io/reader-pods created
$ kubectl auth can-i list pods --as=system:serviceaccount:default:reader
yes
$ kubectl auth can-i list secrets --as=system:serviceaccount:default:reader
no
$ kubectl auth can-i list pods --as=system:serviceaccount:default:reader --namespace=kube-system
no
```

`reader` は、`default` の Pod は一覧できるが、Secret は読めず、`kube-system` の Pod も読めない。`--as` を使うには、ほかのユーザーになりすます権限（`impersonate`）が必要である。管理者はこの権限を持っている。

## `--list`: すべての権限を一覧する

`--list` は、指定した名前空間での、すべての権限を、表で出す。

```console
$ kubectl auth can-i --list --as=system:serviceaccount:default:reader --namespace=default | head -n 7
Resources                                       Non-Resource URLs                      Resource Names   Verbs
selfsubjectreviews.authentication.k8s.io        []                                     []               [create]
selfsubjectaccessreviews.authorization.k8s.io   []                                     []               [create]
selfsubjectrulesreviews.authorization.k8s.io    []                                     []               [create]
clustertrustbundles.certificates.k8s.io         []                                     []               [get list watch]
pods                                            []                                     []               [get list]
                                                [/.well-known/openid-configuration/]   []               [get]
```

最初の 4 行はすべての認証済みのユーザーに許されている権限で、自分の権限を調べる API などである。`pods` の行が作った Role の権限である。

## 断られたときのエラーを読む

権限がない操作は、`Forbidden` のエラーになる。

```console
$ kubectl delete pod nothing --as=system:serviceaccount:default:reader
Error from server (Forbidden): pods "nothing" is forbidden: User "system:serviceaccount:default:reader" cannot delete resource "pods" in API group "" in the namespace "default"
```

メッセージは `User`（誰が）、`delete`（何を）、`resource "pods"`（どのリソースに）、`in the namespace "default"`（どの名前空間で）を示している。足すべき権限はこのメッセージから読み取れる（[「ServiceAccount と Role: Pod に権限を与える」](serviceaccount.md)）。

## 誰がその権限を持っているか

あるユーザーがなぜ権限を持っているのかを調べるには、RoleBinding と ClusterRoleBinding を見る。`-o wide` を付けると、結び付けられた Role と、相手が出る。

```console
$ kubectl get rolebinding -o wide
NAME          ROLE              AGE   USERS   GROUPS   SERVICEACCOUNTS
reader-pods   Role/pod-reader   0s                     default/reader
```

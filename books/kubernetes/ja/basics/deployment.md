# `kubectl create deployment` / `kubectl scale`: Pod の数を保つ

Pod を直接作ると、消えたときに戻らなかった。同じ Pod をいくつ動かしたいかを宣言して、その数を保たせるのが Deployment である。

## Deployment を作る

nginx の Pod を 2 つ動かす Deployment を作る。

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=2
deployment.apps/web created
$ kubectl get deployment web
NAME   READY   UP-TO-DATE   AVAILABLE   AGE
web    2/2     2            2           0s
```

`READY` の `2/2` は動かしたい 2 つのうち、2 つが準備できているという意味である。`UP-TO-DATE` は最新のテンプレートで作られた Pod の数、`AVAILABLE` は利用できる Pod の数である。

Deployment を作ると、ReplicaSet と Pod も、あわせて作られている。

```console
$ kubectl get deployment,replicaset,pods
NAME                  READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/web   2/2     2            2           0s

NAME                             DESIRED   CURRENT   READY   AGE
replicaset.apps/web-689b9bdbdd   2         2         2       0s

NAME                       READY   STATUS    RESTARTS   AGE
pod/web-689b9bdbdd-8ndgc   1/1     Running   0          0s
pod/web-689b9bdbdd-rhsdg   1/1     Running   0          0s
```

Deployment は Pod を直接は作らず、ReplicaSet を作る。ReplicaSet が指定された数の Pod を保つ。名前は Deployment の `web` に、Pod のひな形から計算したハッシュ、Pod のランダムな文字列が順に付く形になっている。この関係は[「Pod、ReplicaSet、Deployment」](../workloads/README.md)の章で詳しく説明する。

## `kubectl scale`: Pod の数を変える

`kubectl scale` で、動かす Pod の数を変える。

```console
$ kubectl scale deployment web --replicas=4
deployment.apps/web scaled
$ kubectl get pods
NAME                   READY   STATUS    RESTARTS   AGE
web-689b9bdbdd-8b4wk   1/1     Running   0          1s
web-689b9bdbdd-8ndgc   1/1     Running   0          1s
web-689b9bdbdd-rhsdg   1/1     Running   0          1s
web-689b9bdbdd-tv5sn   1/1     Running   0          1s
```

Pod の名前の末尾は違うが、ハッシュ（`web-` の次の部分）は同じである。減らすときも同じコマンドを使う。

```console
$ kubectl scale deployment web --replicas=1
deployment.apps/web scaled
$ kubectl get pods
NAME                   READY   STATUS    RESTARTS   AGE
web-689b9bdbdd-8ndgc   1/1     Running   0          61s
```

減らしたときに、どの Pod を止めるかは、Kubernetes が選ぶ。

## Pod を消しても、数は保たれる

Deployment を通して動かしているなら、Pod を消しても、数は元に戻る。

```console
$ kubectl scale deployment web --replicas=3
deployment.apps/web scaled
$ kubectl get pods
NAME                   READY   STATUS    RESTARTS   AGE
web-689b9bdbdd-8ndgc   1/1     Running   0          67s
web-689b9bdbdd-sjnmn   1/1     Running   0          6s
web-689b9bdbdd-x9q5m   1/1     Running   0          6s
$ kubectl delete pod/web-689b9bdbdd-8ndgc
pod "web-689b9bdbdd-8ndgc" deleted from default namespace
$ kubectl get pods
NAME                   READY   STATUS              RESTARTS   AGE
web-689b9bdbdd-4vzcv   0/1     ContainerCreating   0          0s
web-689b9bdbdd-sjnmn   1/1     Running             0          6s
web-689b9bdbdd-x9q5m   1/1     Running             0          6s
```

消した Pod は一覧からなくなり、AGE の短い Pod が代わりに作られている。

## Deployment を消すと、Pod も消える

Deployment を消すと、その ReplicaSet と Pod も、あわせて消える。

```console
$ kubectl delete deployment web
deployment.apps "web" deleted from default namespace
$ kubectl get deployment,replicaset,pods
No resources found in default namespace.
```

ReplicaSet は Deployment を、Pod は ReplicaSet を所有者（`ownerReferences`）として記録している。所有者が消えると、それに属するリソースも、Kubernetes が自動で片付ける。Pod だけを消しても、所有者の ReplicaSet が作り直すので、Pod をなくしたいときは、Deployment を消すか、`kubectl scale` で数を 0 にする。

# Pod、ReplicaSet、Deployment

Pod を一つ消しても、Deployment が数を保って作り直すことは、[「基本的な使い方」](../basics/README.md)で見た。ただ、Pod を作り直しているのは、Deployment そのものではなく、Deployment が作った ReplicaSet である。三つの階層を整理しておくと、更新やトラブルのときに、どのリソースが何に責任を持っているのかが読める。

![Deployment が ReplicaSet を持ち、ReplicaSet が Pod を持つ。更新のたびに、新しい ReplicaSet が作られる](../images/workload-owners.svg)

## Pod: コンテナをまとめる最小の単位

Pod は 1 つ以上のコンテナを入れる、Kubernetes が動かす最小の単位である。Pod の中のコンテナは同じ IP アドレスを共有する。そのため、Pod の中のコンテナ同士は `localhost` で通信できる。Pod は 1 つのノードに置かれるので、コンテナも同じノードで動く。

Pod を、nginx と、補助のコンテナ（サイドカー）の 2 つで作る。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
spec:
  containers:
    - name: nginx
      image: nginx:1.29
    - name: sidecar
      image: busybox:1.37
      args: [sleep, "3600"]
```

```console
$ kubectl apply -f web.yaml
pod/web created
$ kubectl get pod web
NAME   READY   STATUS    RESTARTS   AGE
web    2/2     Running   0          1s
```

`READY` が `2/2` なのは、2 つのコンテナがどちらも準備できているためである。`sidecar` コンテナから `localhost` を呼ぶと、同じ Pod の nginx に届く。`kubectl exec` は、動いているコンテナの中でコマンドを実行するコマンドで、`-c` でコンテナを選ぶ。

```console
$ kubectl exec web -c sidecar -- wget -qO- http://localhost | head -n 5
<!DOCTYPE html>
<html>
<head>
<title>Welcome to nginx!</title>
<style>
```

同じ役割で、1 つの Pod に入れるコンテナは、基本的に 1 つで足りる。同じ IP アドレスとファイルを共有しなければならない、密に結びついた補助のコンテナだけを、同じ Pod に入れる。

## ReplicaSet: Pod の数を保つ

ReplicaSet は指定された数の Pod を保つ。`spec.replicas` の数と、`spec.selector` に合う Pod の数を見比べて、足りなければ、`spec.template` から Pod を作る。多ければ、Pod を止める。

ReplicaSet だけで Pod を保てるが、ReplicaSet は Pod のイメージを新しくするといった、`template` の変更に対応できない。ReplicaSet の `template` を変えても、すでに動いている Pod は入れ替わらない。

## Deployment: 更新を管理する

Deployment は ReplicaSet を管理する。`template` を変更すると、Deployment は新しい ReplicaSet を作り、新しい ReplicaSet の Pod を増やしながら、古い ReplicaSet の Pod を減らす。この入れ替えの進め方を、[「`kubectl rollout`: ローリングアップデートとロールバック」](rollout.md)で説明する。古い ReplicaSet は、Pod が 0 になっても残り、ロールバックに使われる。

## 所有者をたどる

Pod は自分を作った ReplicaSet を、所有者として記録している。ReplicaSet は同じように、Deployment を所有者として記録している。所有者は `kubectl describe` の `Controlled By` に出る。

```console
$ kubectl delete pod web
pod "web" deleted from default namespace
$ kubectl create deployment web --image=nginx:1.29 --replicas=3
deployment.apps/web created
$ kubectl describe pod/web-689b9bdbdd-45lk9 | grep 'Controlled By'
Controlled By:  ReplicaSet/web-689b9bdbdd
$ kubectl describe replicaset.apps/web-689b9bdbdd | grep 'Controlled By'
Controlled By:  Deployment/web
```

所有者を消すと、所有者に属するリソースは、自動で消える。ReplicaSet を消すと Pod が、Deployment を消すと ReplicaSet と Pod がまとめて消える。逆に、Pod を消しても、所有者が作り直す。

# `kubectl get` / `kubectl describe` / `kubectl logs`: 状態を調べる

Pod を作ったあとにすることの大半は、調べることである。動いているか、どのノードにいるか、なぜ起動しないのか、アプリケーションは何を出力したのか。この三つのコマンドで、ほとんどの疑問に答えられる。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
  labels:
    app: web
spec:
  containers:
    - name: nginx
      image: nginx:1.29
```

この節の例では上の YAML で nginx の Pod を一つ作っておく。YAML の書き方は[「マニフェストで状態を宣言する」](../manifest/README.md)で説明する。

```console
$ kubectl apply -f web.yaml
pod/web created
```

## `kubectl get`: 一覧で見る

`kubectl get` は、リソースの種類を指定して、一覧を出す。名前を足すと、そのリソースだけを出す。

```console
$ kubectl get pods
NAME   READY   STATUS    RESTARTS   AGE
web    1/1     Running   0          1s
$ kubectl get pod web
NAME   READY   STATUS    RESTARTS   AGE
web    1/1     Running   0          1s
```

列の意味はリソースの種類ごとに違う。Pod の場合は、`READY` が準備のできたコンテナの数、`STATUS` が Pod の状態、`RESTARTS` がコンテナの再起動回数、`AGE` が作られてからの経過時間である。

リソースの種類は `pod` と `pods` のどちらでも書ける。`po` のような短縮名もある。短縮名は[「`kubectl explain` / `kubectl api-resources`: 書き方を調べる」](../manifest/explain.md)で確かめる。`kubectl get pods,deployments` のように、コンマでつなげば、複数の種類を一度に出せる。

**`kubectl get all` は、すべてのリソースを出さない。** `all` は Pod、Service、Deployment、ReplicaSet など、よく使うリソースの別名で、ConfigMap や Secret、Ingress、PersistentVolumeClaim などは含まれない。

## `kubectl describe`: 詳しく見る

`kubectl describe` は、1 つのリソースの詳細を、人間が読みやすい形で出す。状態に加えて、そのリソースに関するイベントが、最後に付く。

```console
$ kubectl describe pod web
Name:             web
Namespace:        default
Priority:         0
Service Account:  default
Node:             node1/192.168.100.11
Start Time:       Mon, 07 Dec 2026 10:07:17 +0900
Labels:           app=web
Annotations:      <none>
Status:           Running
IP:               10.42.0.17
IPs:
  IP:  10.42.0.17
Containers:
  nginx:
    Container ID:   containerd://38199d05703c0d3cc680d06f144d66084e2bec72e935eb3b3a3a55321014df6e
    Image:          nginx:1.29
    Image ID:       docker.io/library/nginx@sha256:1881968aff6f7cdcc4b888c00a11f4ce241ad7ec957e0cb4a9e19e93a3ff87ea
    Port:           <none>
    Host Port:      <none>
    State:          Running
      Started:      Mon, 07 Dec 2026 10:07:17 +0900
    Ready:          True
    Restart Count:  0
    Environment:    <none>
    Mounts:
      /var/run/secrets/kubernetes.io/serviceaccount from kube-api-access-zddxd (ro)
Conditions:
  Type                        Status
  PodReadyToStartContainers   True
  Initialized                 True
  Ready                       True
  ContainersReady             True
  PodScheduled                True
Volumes:
  kube-api-access-zddxd:
    Type:                    Projected (a volume that contains injected data from multiple sources)
    TokenExpirationSeconds:  3607
    ConfigMapName:           kube-root-ca.crt
    Optional:                false
    DownwardAPI:             true
QoS Class:                   BestEffort
Node-Selectors:              <none>
Tolerations:                 node.kubernetes.io/not-ready:NoExecute op=Exists for 300s
                             node.kubernetes.io/unreachable:NoExecute op=Exists for 300s
Events:
  Type    Reason     Age   From               Message
  ----    ------     ----  ----               -------
  Normal  Scheduled  0s    default-scheduler  Successfully assigned default/web to node1
  Normal  Pulled     1s    kubelet            spec.containers{nginx}: Container image "nginx:1.29" already present on machine and can be accessed by the pod
  Normal  Created    1s    kubelet            spec.containers{nginx}: Container created
  Normal  Started    1s    kubelet            spec.containers{nginx}: Container started
```

出力の見どころは三つある。`Node` は、Pod が動いているノードと、そのノードの IP アドレスである。`Containers` は、コンテナごとのイメージ、状態、再起動回数を示す。末尾の `Events` は、スケジューラーが Pod を割り当てたこと、kubelet がコンテナを作って起動したことのような、Pod に起きた出来事を時刻順に並べる。Pod が起動しないときは、まず `Events` を読む。

## `kubectl logs`: コンテナの出力を読む

`kubectl logs` は、コンテナが標準出力と標準エラーに出力したものを表示する。nginx のコンテナは起動の過程と、受け付けたリクエストを出力する。出力は何十行にもなることがあるので、`--tail` で最後の行数を絞る。

```console
$ kubectl logs web --tail=5
2026/12/07 01:07:18 [notice] 1#1: start worker process 32
2026/12/07 01:07:18 [notice] 1#1: start worker process 33
2026/12/07 01:07:18 [notice] 1#1: start worker process 34
2026/12/07 01:07:18 [notice] 1#1: start worker process 35
2026/12/07 01:07:18 [notice] 1#1: start worker process 36
```

`--since` を使うと、指定した期間より新しい行だけを表示できる。ここでは、Pod を作ってから数秒しかたっていないので、`--since=1m` で絞っても、出力の行は減らない。`--tail=2` は、最後の 2 行だけを出す。

```console
$ kubectl logs web --since=1m --tail=2
2026/12/07 01:07:18 [notice] 1#1: start worker process 35
2026/12/07 01:07:18 [notice] 1#1: start worker process 36
```

`-f`（`--follow`）を付けると、新しい出力を表示し続ける。止めるときは Ctrl+C を押す。Pod の中に複数のコンテナがあるときは、`-c` でコンテナの名前を指定する。コンテナが再起動したあとで、再起動の前の出力を見る方法は[「`ImagePullBackOff` と `CrashLoopBackOff`」](../symptoms/backoff.md)で説明する。

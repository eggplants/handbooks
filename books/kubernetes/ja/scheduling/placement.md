# `nodeSelector` / `affinity` / `tolerations`: Pod を置くノードを決める

SSD を積んだノードで動かしたい。同じアプリケーションの Pod は別々のノードに分けたい。特定の用途のために確保したノードに、ほかの Pod を置かせたくない。スケジューラーの既定の動きでは足りないときは、Pod やノードに条件を書く。

この節の例は `node1` と `node2` の 2 ノードのクラスターで動かしている。

## `nodeSelector`: ラベルの付いたノードに置く

ノードにもラベルを付けられる。`node2` に `disk=ssd` のラベルを付ける。

```console
$ kubectl label node node2 disk=ssd
node/node2 labeled
$ kubectl get nodes -L disk
NAME    STATUS   ROLES           AGE   VERSION        DISK
node1   Ready    control-plane   11m   v1.37.2+k3s1
node2   Ready    <none>          68s   v1.37.2+k3s1   ssd
```

Pod の `spec.nodeSelector` に、ノードのラベルを書くと、その条件に合うノードにだけ置かれる。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: ssd-pod
spec:
  nodeSelector:
    disk: ssd
  containers:
    - name: app
      image: nginx:1.29
```

```console
$ kubectl apply -f ssd.yaml
pod/ssd-pod created
$ kubectl get pod ssd-pod -o wide
NAME      READY   STATUS    RESTARTS   AGE   IP          NODE    NOMINATED NODE   READINESS GATES
ssd-pod   1/1     Running   0          1s    10.42.3.6   node2   <none>           <none>
```

条件に合うノードがなければ、Pod は `Pending` のまま動かない。`disk=hdd` のノードがないクラスターで、`disk: hdd` を指定してみる。

```console
$ kubectl run hdd-pod --image=nginx:1.29 --overrides='{"spec":{"nodeSelector":{"disk":"hdd"}}}'
pod/hdd-pod created
$ kubectl get pod hdd-pod
NAME      READY   STATUS    RESTARTS   AGE
hdd-pod   0/1     Pending   0          4s
$ kubectl describe pod hdd-pod | sed -n '/^Events:/,$p'
Events:
  Type     Reason            Age   From               Message
  ----     ------            ----  ----               -------
  Warning  FailedScheduling  4s    default-scheduler  0/2 nodes are available: 2 node(s) didn't match Pod's node affinity/selector. preemption: 0/2 nodes are available: 2 Preemption is not helpful for scheduling.
```

## `affinity`: 条件を柔らかく書く

`nodeSelector` は、条件を満たすノードにしか置けない。`affinity` を使うと、「必ず」の条件と、「できれば」の条件を書き分けられる。

| キー | 意味 |
|---|---|
| `requiredDuringSchedulingIgnoredDuringExecution` | 必ず満たす条件。満たすノードがなければ、Pod は `Pending` になる |
| `preferredDuringSchedulingIgnoredDuringExecution` | できれば満たす条件。`weight`（1 から 100）が大きいほど、優先される。満たすノードがなくても、Pod は置かれる |

名前の `IgnoredDuringExecution` は、Pod が動き出したあとにノードのラベルが変わっても、Pod は追い出されないことを表している。

`disk=ssd` のノードを優先するが、なくても動かしたい Pod は次のように書く。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: prefer-ssd
spec:
  affinity:
    nodeAffinity:
      preferredDuringSchedulingIgnoredDuringExecution:
        - weight: 100
          preference:
            matchExpressions:
              - key: disk
                operator: In
                values: [ssd]
  containers:
    - name: app
      image: nginx:1.29
```

```console
$ kubectl apply -f prefer-ssd.yaml
pod/prefer-ssd created
$ kubectl get pod prefer-ssd -o wide
NAME         READY   STATUS    RESTARTS   AGE   IP          NODE    NOMINATED NODE   READINESS GATES
prefer-ssd   1/1     Running   0          0s    10.42.3.7   node2   <none>           <none>
```

`matchExpressions` の `operator` には `In`、`NotIn`、`Exists`、`DoesNotExist`、`Gt`、`Lt` を使える。

## `podAntiAffinity` / `topologySpreadConstraints`: Pod を分ける

同じアプリケーションの Pod が同じノードに集まると、そのノードが止まったときに、すべてが止まる。`podAntiAffinity` は、同じラベルの Pod がすでにいるノードを避ける。`topologyKey` で、避ける単位を決める。`kubernetes.io/hostname` は、ノードごとである。

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: anti
spec:
  replicas: 3
  selector:
    matchLabels:
      app: anti
  template:
    metadata:
      labels:
        app: anti
    spec:
      affinity:
        podAntiAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            - labelSelector:
                matchLabels:
                  app: anti
              topologyKey: kubernetes.io/hostname
      containers:
        - name: app
          image: nginx:1.29
```

```console
$ kubectl apply -f anti.yaml
deployment.apps/anti created
$ kubectl get pods -l app=anti -o wide
NAME                    READY   STATUS    RESTARTS   AGE   IP            NODE     NOMINATED NODE   READINESS GATES
anti-6c76f97875-cm8sq   1/1     Running   0          8s    10.42.0.101   node1    <none>           <none>
anti-6c76f97875-k6nwz   1/1     Running   0          8s    10.42.3.8     node2    <none>           <none>
anti-6c76f97875-p8248   0/1     Pending   0          8s    <none>        <none>   <none>           <none>
```

ノードは 2 つしかないので、3 つめの Pod は置き先がなく、`Pending` になる。「必ず」の条件を書いたので、置き先がなければ待つ。

```console
$ kubectl describe pod/anti-6c76f97875-p8248 | sed -n '/^Events:/,$p'
Events:
  Type     Reason            Age   From               Message
  ----     ------            ----  ----               -------
  Warning  FailedScheduling  8s    default-scheduler  0/2 nodes are available: 2 node(s) didn't match pod anti-affinity rules. preemption: 0/2 nodes are available: 2 No preemption victims found for incoming pod.
```

`topologySpreadConstraints` は、Pod の数の偏りに、上限を決める。`maxSkew` は、ノードの間で許す Pod の数の差で、`whenUnsatisfiable: DoNotSchedule` なら、差が上限を超える置き方しかできないとき、Pod を置かずに `Pending` のままにする。`podAntiAffinity` と違い、ノードの数より Pod が多くても、差が上限に収まる置き方があれば置ける。

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: spread
spec:
  replicas: 5
  selector:
    matchLabels:
      app: spread
  template:
    metadata:
      labels:
        app: spread
    spec:
      topologySpreadConstraints:
        - maxSkew: 1
          topologyKey: kubernetes.io/hostname
          whenUnsatisfiable: DoNotSchedule
          labelSelector:
            matchLabels:
              app: spread
      containers:
        - name: app
          image: nginx:1.29
```

```console
$ kubectl delete deployment anti
deployment.apps "anti" deleted from default namespace
$ kubectl apply -f spread.yaml
deployment.apps/spread created
$ kubectl get pods -l app=spread -o custom-columns=NAME:.metadata.name,NODE:.spec.nodeName
NAME                      NODE
spread-6784b5c877-8f6fr   node2
spread-6784b5c877-bb99z   node2
spread-6784b5c877-gzzpb   node1
spread-6784b5c877-rnxzv   node1
spread-6784b5c877-v4km4   node2
```

5 つの Pod が 3 つと 2 つに分かれた。差は 1 以内である。

## テイントと `tolerations`: 置かせたくないノードを作る

ノードの側から、Pod を拒むには、テイントを付ける。テイントは `キー=値:効果` の形で、`kubectl taint` で付ける。`node2` を、`dedicated=batch` の用途のために確保して、許可のない Pod を置かせないようにする。

```console
$ kubectl taint nodes node2 dedicated=batch:NoSchedule
node/node2 tainted
$ kubectl describe node node2 | grep Taints
Taints:             dedicated=batch:NoSchedule
```

効果には次の三つがある。

| 効果 | 意味 |
|---|---|
| `NoSchedule` | 許可のない Pod を、新しく置かない。すでに動いている Pod は、そのまま |
| `PreferNoSchedule` | 許可のない Pod は、できれば置かない |
| `NoExecute` | 許可のない Pod を新しく置かず、すでに動いている許可のない Pod も追い出す |

許可のない Pod は `node1` にだけ置かれる。

```console
$ kubectl delete deployment spread
deployment.apps "spread" deleted from default namespace
$ kubectl create deployment plain --image=nginx:1.29 --replicas=4
deployment.apps/plain created
$ kubectl get pods -l app=plain -o custom-columns=NAME:.metadata.name,NODE:.spec.nodeName
NAME                    NODE
plain-9d7c77b74-94c8t   node1
plain-9d7c77b74-kzrlr   node1
plain-9d7c77b74-x7hsm   node1
plain-9d7c77b74-zcc5d   node1
```

Pod がテイントを許可するには、`tolerations` を書く。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: batch-pod
spec:
  tolerations:
    - key: dedicated
      operator: Equal
      value: batch
      effect: NoSchedule
  nodeSelector:
    disk: ssd
  containers:
    - name: app
      image: nginx:1.29
```

```console
$ kubectl apply -f batch.yaml
pod/batch-pod created
$ kubectl get pod batch-pod -o wide
NAME        READY   STATUS    RESTARTS   AGE   IP           NODE    NOMINATED NODE   READINESS GATES
batch-pod   1/1     Running   0          1s    10.42.3.12   node2   <none>           <none>
```

`tolerations` は、テイントの付いたノードに置いてもよい、という許可で、そのノードに置く指示ではない。置き先を `node2` に決めるために、`nodeSelector` も併せて書いた。テイントを外すには、キーと効果の後ろに `-` を付ける。

```console
$ kubectl taint nodes node2 dedicated=batch:NoSchedule-
node/node2 untainted
```

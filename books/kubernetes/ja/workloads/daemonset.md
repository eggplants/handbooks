# DaemonSet: 全ノードで動かす

ログを集めるエージェントや、ノードの状態を監視するエージェントは、ノードごとに 1 つずつ動いていてほしい。Deployment で「ノードの数だけ」の Pod を作っても、2 つの Pod が同じノードに置かれるかもしれない。DaemonSet は各ノードに Pod を 1 つずつ置くリソースである。ノードが増えれば Pod も増え、ノードが減れば Pod も消える。

この節の例は `node1` に `node2` を加えた 2 ノードのクラスターで動かしている。

## DaemonSet を見る

k3s の Traefik のために使われている `svclb-traefik` は、DaemonSet である。

```console
$ kubectl get daemonset --namespace kube-system
NAME                     DESIRED   CURRENT   READY   UP-TO-DATE   AVAILABLE   NODE SELECTOR   AGE
svclb-traefik-0468dc76   2         2         2       2            2           <none>          9m7s
```

`DESIRED` は、Pod を置くべきノードの数、`CURRENT` は作られた Pod の数、`READY` は準備のできた Pod の数である。ノードが 2 つなので、どれも 2 になっている。

## DaemonSet を作る

Pod が動いているノードの名前を出力する DaemonSet を作る。ノードの名前は Pod のフィールドを環境変数に渡す `fieldRef` で、`spec.nodeName` から取る。

```yaml
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: node-info
spec:
  selector:
    matchLabels:
      app: node-info
  template:
    metadata:
      labels:
        app: node-info
    spec:
      containers:
        - name: app
          image: busybox:1.37
          args: [sh, -c, "while true; do echo running on $NODE_NAME; sleep 30; done"]
          env:
            - name: NODE_NAME
              valueFrom:
                fieldRef:
                  fieldPath: spec.nodeName
```

Deployment と違い、`replicas` はない。Pod の数はノードの数で決まる。

```console
$ kubectl apply -f node-info.yaml
daemonset.apps/node-info created
$ kubectl get pods -l app=node-info -o wide
NAME              READY   STATUS    RESTARTS   AGE   IP           NODE    NOMINATED NODE   READINESS GATES
node-info-2dggj   1/1     Running   0          1s    10.42.0.89   node1   <none>           <none>
node-info-4xzkm   1/1     Running   0          1s    10.42.2.3    node2   <none>           <none>
$ kubectl logs -l app=node-info --prefix
[pod/node-info-4xzkm/app] running on node2
[pod/node-info-2dggj/app] running on node1
```

ノードごとに Pod が 1 つずつ作られて、それぞれが自分のノードの名前を出力している。`--prefix` は、ログの各行に、Pod とコンテナの名前を付ける。

## 一部のノードにだけ置く

`nodeSelector` を使うと、ラベルの付いたノードにだけ Pod を置ける。`node2` に `role=edge` のラベルを付けて、`role=edge` のノードにだけ置く DaemonSet を作る。

```yaml
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: edge-info
spec:
  selector:
    matchLabels:
      app: edge-info
  template:
    metadata:
      labels:
        app: edge-info
    spec:
      nodeSelector:
        role: edge
      containers:
        - name: app
          image: busybox:1.37
          args: [sleep, "3600"]
```

```console
$ kubectl label node node2 role=edge
node/node2 labeled
$ kubectl apply -f edge-info.yaml
daemonset.apps/edge-info created
$ kubectl get daemonset edge-info
NAME        DESIRED   CURRENT   READY   UP-TO-DATE   AVAILABLE   NODE SELECTOR   AGE
edge-info   1         1         1       1            1           role=edge       1s
$ kubectl get pods -l app=edge-info -o wide
NAME              READY   STATUS    RESTARTS   AGE   IP          NODE    NOMINATED NODE   READINESS GATES
edge-info-gcwxh   1/1     Running   0          1s    10.42.2.4   node2   <none>           <none>
```

`DESIRED` が 1 になって、Pod は `node2` にだけ作られた。

## コントロールプレーンのノードに置くには

kubeadm で作ったクラスターのコントロールプレーンのノードには、`node-role.kubernetes.io/control-plane:NoSchedule` というテイントが付いている。テイントは条件を満たさない Pod を、そのノードに置かせないための印である。DaemonSet でコントロールプレーンのノードにも Pod を置きたいときは、`tolerations` でそのテイントを許可する。k3s の server ノードには、このテイントが付いていないので、何も書かなくても Pod が置かれる。

```console
$ kubectl describe node node1 | grep Taints
Taints:             <none>
```

テイントと `tolerations` は[「`nodeSelector` / `affinity` / `tolerations`: Pod を置くノードを決める」](../scheduling/placement.md)で説明する。

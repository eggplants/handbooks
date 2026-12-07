# Pending のまま動かない

Pod を作ったのに、動き出さない。Pod のフェーズが `Pending` の間は、Pod が API サーバーに受け付けられたが、コンテナがまだ動いていない。スケジュール待ちのほか、ボリュームの準備やイメージの取得も含み、`STATUS` の列には、そのうち進んだ段階が `Pending` や `ContainerCreating` として出る。待っているのがどれなのかは、`Events` を読むと分かる。

## `FailedScheduling`: 置けるノードがない

スケジューラーが置き先を見つけられないと、`Events` に `FailedScheduling` が出る。メッセージの `0/1 nodes are available` は 1 つのノードのうち、使えるノードが 0 であることを表し、その後ろに、除外された理由が該当するノードの数つきで続く。

| メッセージ | 原因 | 見るところ |
|---|---|---|
| `Insufficient cpu`、`Insufficient memory` | `requests` に見合う空きがない | [「`resources`: CPU とメモリを割り当てる」](../workloads/resources.md) |
| `didn't match Pod's node affinity/selector` | `nodeSelector` や `nodeAffinity` に合うノードがない | [「`nodeSelector` / `affinity` / `tolerations`: Pod を置くノードを決める」](../scheduling/placement.md) |
| `had untolerated taint(s)` | ノードのテイントを許可していない | 同上 |
| `didn't match pod anti-affinity rules` | `podAntiAffinity` を満たすノードがない | 同上 |
| `persistentvolumeclaim "…" not found` | 使う PVC が存在しない | [「PersistentVolumeClaim: 消えないストレージを使う」](../storage/pvc.md) |

ノードにテイントを付けて、許可のない Pod を作ると、次のようになる。ここでは `node1` だけのクラスターで、`node1` に、toleration を持たない Pod を置かせないテイントを付ける。

```console
$ kubectl taint nodes node1 maintenance=true:NoSchedule
node/node1 tainted
$ kubectl run tainted --image=nginx:1.29
pod/tainted created
$ kubectl describe pod tainted | sed -n '/^Events:/,$p'
Events:
  Type     Reason            Age   From               Message
  ----     ------            ----  ----               -------
  Warning  FailedScheduling  3s    default-scheduler  0/1 nodes are available: 1 node(s) had untolerated taint(s). preemption: 0/1 nodes are available: 1 Preemption is not helpful for scheduling.
$ kubectl taint nodes node1 maintenance=true:NoSchedule-
node/node1 untainted
```

テイントを外すと、Pod は置かれて動きはじめる。

存在しない PVC を使う Pod は、PVC が見つからないことで、スケジュールが止まる。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: nopvc
spec:
  containers:
    - name: app
      image: nginx:1.29
      volumeMounts:
        - name: data
          mountPath: /data
  volumes:
    - name: data
      persistentVolumeClaim:
        claimName: no-such-claim
```

```console
$ kubectl apply -f nopvc.yaml
pod/nopvc created
$ kubectl describe pod nopvc | sed -n '/^Events:/,$p'
Events:
  Type     Reason            Age   From               Message
  ----     ------            ----  ----               -------
  Warning  FailedScheduling  4s    default-scheduler  0/1 nodes are available: persistentvolumeclaim "no-such-claim" not found. not found
```

メッセージの `persistentvolumeclaim "no-such-claim" not found` から、PVC の名前の間違いか、作り忘れかを疑える。

## `ContainerCreating` のまま進まない

ノードが決まっているのに、`ContainerCreating` のまま進まないことがある。kubelet がコンテナを作る前の準備で、止まっている。原因には、ボリュームのマウントがある。存在しない ConfigMap をマウントする Pod を作る。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: nocm
spec:
  containers:
    - name: app
      image: nginx:1.29
      volumeMounts:
        - name: cfg
          mountPath: /cfg
  volumes:
    - name: cfg
      configMap:
        name: missing
```

```console
$ kubectl apply -f nocm.yaml
pod/nocm created
$ kubectl get pod nocm
NAME   READY   STATUS              RESTARTS   AGE
nocm   0/1     ContainerCreating   0          8s
$ kubectl describe pod nocm | sed -n '/^Events:/,$p'
Events:
  Type     Reason       Age              From               Message
  ----     ------       ----             ----               -------
  Normal   Scheduled    8s               default-scheduler  Successfully assigned default/nocm to node1
  Warning  FailedMount  0s (x5 over 7s)  kubelet            MountVolume.SetUp failed for volume "cfg" : configmap "missing" not found
```

`Scheduled` のあとに、kubelet が出した `FailedMount` の行から、ConfigMap `missing` が見つからないことが分かる。ConfigMap を作れば、kubelet が再試行して、Pod は動きはじめる。

```console
$ kubectl create configmap missing --from-literal=key=value
configmap/missing created
$ kubectl get pod nocm
NAME   READY   STATUS    RESTARTS   AGE
nocm   1/1     Running   0          16s
```

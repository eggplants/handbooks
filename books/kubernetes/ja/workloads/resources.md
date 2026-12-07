# `resources`: CPU とメモリを割り当てる

一つのノードの CPU とメモリには限りがある。スケジューラーが Pod を置くノードを選ぶには、その Pod がどれだけ必要なのかを知らなければならない。`requests` がなければ、スケジューラーは必要な量を知らないまま、ノードに Pod を詰め込んでしまう。`limits` がなければ、一つのコンテナがノードのメモリを使い切り、同じノードの別の Pod が影響を受ける。コンテナが必要とする量と、使ってよい上限は、`resources` に書いて Kubernetes に伝える。

## `requests` / `limits`

`resources` には二つのものを書く。

| キー | 意味 |
|---|---|
| `requests` | コンテナが必要とする量。スケジューラーは、この量が空いているノードにだけ、Pod を置く |
| `limits` | コンテナが使ってよい上限。CPU が上限に達すると処理が遅くなり、メモリが上限を超えるとコンテナが強制終了される |

CPU は `1` で 1 コア、`500m` で 0.5 コアを表す。`m` は千分の一の単位である。メモリは `128Mi` や `1Gi` のように、2 の累乗の単位で書く。`128M` のように `i` のない単位は 10 の累乗の単位で、少し違う量になる。

```yaml
resources:
  requests:
    cpu: 250m
    memory: 128Mi
  limits:
    cpu: 500m
    memory: 256Mi
```

## `requests` を満たせないと、Pod は動かない

ノードの空きを超える CPU を `requests` に書くと、スケジューラーは Pod を置けるノードを見つけられない。100 コアを要求する Pod を作ってみる。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: big-demo
spec:
  containers:
    - name: app
      image: nginx:1.29
      resources:
        requests:
          cpu: "100"
```

```console
$ kubectl apply -f big.yaml
pod/big-demo created
$ kubectl get pod big-demo
NAME       READY   STATUS    RESTARTS   AGE
big-demo   0/1     Pending   0          4s
$ kubectl describe pod big-demo | sed -n '/^Events:/,$p'
Events:
  Type     Reason            Age   From               Message
  ----     ------            ----  ----               -------
  Warning  FailedScheduling  4s    default-scheduler  0/1 nodes are available: 1 Insufficient cpu. preemption: 0/1 nodes are available: 1 Preemption is not helpful for scheduling.
```

Pod は `Pending` のまま動かない。`FailedScheduling` のイベントが、CPU が足りないことを知らせる。Pod が `Pending` になる原因と見分け方は、[「Pending のまま動かない」](../symptoms/pending.md)でも説明する。

## `limits` のメモリを超えると、`OOMKilled`

コンテナがメモリの上限を超えると、カーネルがコンテナのプロセスを強制終了する。メモリの上限を 30Mi にした Pod で、100MB を書き込んでみる。`/dev/shm` はメモリ上のファイルシステムなので、書き込んだぶんが、コンテナのメモリとして数えられる。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: oom-demo
spec:
  restartPolicy: Never
  containers:
    - name: app
      image: busybox:1.37
      args: [sh, -c, "dd if=/dev/zero of=/dev/shm/fill bs=1M count=100; sleep 5"]
      resources:
        limits:
          memory: 30Mi
```

```console
$ kubectl apply -f oom.yaml
pod/oom-demo created
$ kubectl get pod oom-demo
NAME       READY   STATUS      RESTARTS   AGE
oom-demo   0/1     OOMKilled   0          12s
$ kubectl describe pod oom-demo | grep -E 'Reason:|Exit Code'
      Reason:       OOMKilled
      Exit Code:    137
```

`STATUS` が `OOMKilled` になった。終了コードの 137 はシグナル 9（`SIGKILL`）で終了したことを表す（128 にシグナルの番号を足した値）。`restartPolicy` が `Always`（Deployment の Pod の既定）なら、コンテナは再起動され、また上限を超えて、`CrashLoopBackOff` を繰り返す。CPU の上限を超えたときは、強制終了ではなく、CPU の割り当てが絞られて、処理が遅くなる。

## QoS クラス

Kubernetes は `resources` の書き方から、Pod を三つの QoS クラスに分ける。

| QoS クラス | 条件 |
|---|---|
| `Guaranteed` | すべてのコンテナが、CPU とメモリの両方に、`requests` と `limits` を同じ値で書いている |
| `Burstable` | `Guaranteed` ではなく、どこかに `requests` か `limits` が書いてある |
| `BestEffort` | どのコンテナにも、`requests` も `limits` も書いていない |

ノードのメモリが足りなくなったとき、kubelet は `requests` を超えて使っている Pod から先に退避させる。`requests` のない `BestEffort` の Pod は使っているぶんがすべて超過になるので、最初の候補になる。

三つのクラスの Pod を作って、QoS クラスを確かめる。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: guaranteed
spec:
  containers:
    - name: app
      image: nginx:1.29
      resources:
        requests: {cpu: 100m, memory: 64Mi}
        limits: {cpu: 100m, memory: 64Mi}
---
apiVersion: v1
kind: Pod
metadata:
  name: burstable
spec:
  containers:
    - name: app
      image: nginx:1.29
      resources:
        requests: {cpu: 100m}
---
apiVersion: v1
kind: Pod
metadata:
  name: besteffort
spec:
  containers:
    - name: app
      image: nginx:1.29
```

```console
$ kubectl delete pod big-demo oom-demo
pod "big-demo" deleted from default namespace
pod "oom-demo" deleted from default namespace
$ kubectl apply -f qos.yaml
pod/guaranteed created
pod/burstable created
pod/besteffort created
$ kubectl get pods -o custom-columns=NAME:.metadata.name,QOS:.status.qosClass
NAME         QOS
besteffort   BestEffort
burstable    Burstable
guaranteed   Guaranteed
```

## 名前空間ごとの既定値と上限

`resources` を書き忘れた Pod を防ぐために、名前空間に LimitRange を作ると、書かれていないときの既定値や、コンテナごとの上限を決められる。ResourceQuota は名前空間全体で使える CPU、メモリ、Pod の数の合計に上限を付ける。複数のチームで一つのクラスターを使うときに、使いすぎを防ぐために使う。

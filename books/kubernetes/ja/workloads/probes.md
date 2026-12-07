# `startupProbe` / `readinessProbe` / `livenessProbe`: 起動と準備の完了を伝える

コンテナのプロセスが動いていることと、アプリケーションがリクエストを受けられることは、同じではない。起動した直後は、設定やキャッシュを読み込んでいる最中かもしれない。しばらく動いたあとで、プロセスは残っているのに、ロックして応答しなくなるかもしれない。Kubernetes は、コンテナを起動した時点で動いているとみなすので、アプリケーションの状態は、プローブで調べさせる。

## 三つのプローブ

プローブは、kubelet がコンテナに対して定期的に実行する検査である。検査の結果によって、Kubernetes がすることが違う。

| プローブ | 失敗したときにすること |
|---|---|
| `readinessProbe` | Pod を Service の届け先から外す。コンテナは再起動しない |
| `livenessProbe` | コンテナを再起動する |
| `startupProbe` | 失敗が続くと、コンテナを再起動する |

`readinessProbe` は、準備ができているかを調べる。成功すれば Pod は Service の届け先に入る。起動に時間がかかるアプリケーションが、準備ができる前にリクエストを受けないようにするために使う。更新のときも、準備のできていない新しい Pod は利用できる Pod の数に入らないので、古い Pod は止まらない。

`livenessProbe` は、動き続けているかを調べる。ロックして応答しなくなったプロセスは、再起動するしかない。

`startupProbe` は、起動に長くかかるアプリケーションを、`livenessProbe` が起動の途中で再起動してしまうのを防ぐ。起動が終わるまでの猶予を、`startupProbe` の `failureThreshold` と `periodSeconds` の積で決める。

## 検査の方法とパラメーター

検査の方法は次のうちの一つを選ぶ。

| 方法 | 成功の条件 |
|---|---|
| `httpGet` | HTTP のリクエストに、200 以上 400 未満のステータスコードが返る |
| `tcpSocket` | 指定したポートに接続できる |
| `exec` | コンテナの中でコマンドを実行して、終了ステータスが 0 になる |
| `grpc` | gRPC のヘルスチェックが成功する |

検査のタイミングはプローブごとに、次のパラメーターで決める。

| キー | 意味 | 既定値 |
|---|---|---|
| `initialDelaySeconds` | コンテナを起動してから、最初の検査までの秒数 | 0 |
| `periodSeconds` | 検査の間隔の秒数 | 10 |
| `timeoutSeconds` | 検査を待つ秒数 | 1 |
| `successThreshold` | 失敗のあとで成功とみなすまでの、連続の成功回数 | 1 |
| `failureThreshold` | 失敗とみなすまでの、連続の失敗回数 | 3 |

## `readinessProbe`: 準備ができるまで Service に出さない

`/tmp/ready` というファイルがあれば準備できている、という `readinessProbe` を持つ Pod を作る。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: ready-demo
  labels:
    app: ready-demo
spec:
  containers:
    - name: app
      image: nginx:1.29
      readinessProbe:
        exec:
          command: [cat, /tmp/ready]
        periodSeconds: 2
```

```console
$ kubectl apply -f ready.yaml
pod/ready-demo created
$ kubectl get pod ready-demo
NAME         READY   STATUS    RESTARTS   AGE
ready-demo   0/1     Running   0          6s
```

コンテナは `Running` だが、`READY` は `0/1` である。`kubectl describe` の `Events` に、プローブが失敗した理由が出る。

```console
$ kubectl describe pod ready-demo | grep -E 'Readiness|Unhealthy'
    Readiness:      exec [cat /tmp/ready] delay=0s timeout=1s period=2s successThreshold=1 failureThreshold=3
  Warning  Unhealthy  1s (x4 over 5s)  kubelet            spec.containers{app}: Readiness probe failed: cat: /tmp/ready: No such file or directory
```

ファイルを作ると、次の検査から成功して、Pod が準備完了になる。

```console
$ kubectl exec ready-demo -- touch /tmp/ready
$ kubectl get pod ready-demo
NAME         READY   STATUS    RESTARTS   AGE
ready-demo   1/1     Running   0          11s
```

`readinessProbe` が失敗しているあいだは、この Pod は Service の届け先に含まれない。`kubectl describe service` の `Endpoints` が空になる。

## `livenessProbe`: 動かなくなったコンテナを再起動する

次の Pod のコンテナは `/tmp/healthy` を作って 10 秒待ち、削除してから眠る。`livenessProbe` は `/tmp/healthy` を調べるので、10 秒後から失敗しはじめて、コンテナは再起動される。コンテナの終了を待たず、待ち時間を短くするために、`terminationGracePeriodSeconds` を 1 秒にしている。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: live-demo
spec:
  terminationGracePeriodSeconds: 1
  containers:
    - name: app
      image: busybox:1.37
      args: [sh, -c, "touch /tmp/healthy; sleep 10; rm -f /tmp/healthy; sleep 600"]
      livenessProbe:
        exec:
          command: [cat, /tmp/healthy]
        initialDelaySeconds: 3
        periodSeconds: 3
        failureThreshold: 2
```

```console
$ kubectl apply -f live.yaml
pod/live-demo created
$ kubectl get pod live-demo
NAME        READY   STATUS    RESTARTS      AGE
live-demo   1/1     Running   1 (13s ago)   30s
$ kubectl describe pod live-demo | sed -n '/^Events:/,$p'
Events:
  Type     Reason     Age                From               Message
  ----     ------     ----               ----               -------
  Normal   Scheduled  30s                default-scheduler  Successfully assigned default/live-demo to node1
  Warning  Unhealthy  15s (x2 over 18s)  kubelet            spec.containers{app}: Liveness probe failed: cat: can't open '/tmp/healthy': No such file or directory
  Normal   Killing    15s                kubelet            spec.containers{app}: Container app failed liveness probe, will be restarted
  Normal   Pulled     13s (x2 over 30s)  kubelet            spec.containers{app}: Container image "busybox:1.37" already present on machine and can be accessed by the pod
  Normal   Created    13s (x2 over 30s)  kubelet            spec.containers{app}: Container created
  Normal   Started    13s (x2 over 30s)  kubelet            spec.containers{app}: Container started
```

`RESTARTS` が 1 以上になっている。`Events` には、プローブが失敗したことと、それを理由にコンテナが再起動されたことが並ぶ。`livenessProbe` が再起動するのはコンテナで、Pod は作り直されない。Pod の IP アドレスも変わらない。

## `startupProbe`: 起動の遅いコンテナを守る

起動に 1 分かかるアプリケーションに、`livenessProbe` だけを付けると、既定の設定では 30 秒（10 秒ごと、3 回）で失敗とみなされるので、起動の途中で再起動されてしまう。`initialDelaySeconds` を 60 秒以上にすれば避けられるが、その秒数のあいだは起動後に動かなくなったことも検出できない。`startupProbe` なら、起動のあいだだけ猶予を広く取り、起動したあとは、短い間隔の `livenessProbe` で調べられる。

```yaml
startupProbe:
  httpGet:
    path: /healthz
    port: 8080
  periodSeconds: 5
  failureThreshold: 30
livenessProbe:
  httpGet:
    path: /healthz
    port: 8080
  periodSeconds: 5
```

この設定では、`startupProbe` が成功するまで、最大で 5 秒 × 30 回 = 150 秒、起動を待つ。成功するまで、`livenessProbe` と `readinessProbe` は動かない。成功したあとは、`startupProbe` が動かなくなり、`livenessProbe` が 5 秒ごとに調べる。

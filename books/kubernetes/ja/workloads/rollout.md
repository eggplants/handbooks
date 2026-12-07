# `kubectl rollout`: ローリングアップデートとロールバック

nginx のバージョンを上げたい。Pod を全部止めてから作り直すと、そのあいだ、サービスが止まる。Deployment は新しい Pod を少しずつ増やし、古い Pod を少しずつ減らして入れ替える。この方式をローリングアップデートと呼ぶ。入れ替えの記録は、リビジョンとして残るので、問題が起きたときは、前のバージョンに戻せる。

## イメージを更新する

まず、nginx 1.28 の Pod を 3 つ動かす。

```console
$ kubectl create deployment web --image=nginx:1.28 --replicas=3
deployment.apps/web created
```

`kubectl set image` で、コンテナのイメージを 1.29 に変える。`nginx=nginx:1.29` は、`コンテナの名前=イメージ` の形である。`kubectl create deployment` は、コンテナを、イメージの名前から取った `nginx` という名前で作る。

```console
$ kubectl set image deployment/web nginx=nginx:1.29
deployment.apps/web image updated
$ kubectl rollout status deployment/web
Waiting for deployment "web" rollout to finish: 1 out of 3 new replicas have been updated...
Waiting for deployment "web" rollout to finish: 1 out of 3 new replicas have been updated...
Waiting for deployment "web" rollout to finish: 1 out of 3 new replicas have been updated...
Waiting for deployment "web" rollout to finish: 2 out of 3 new replicas have been updated...
Waiting for deployment "web" rollout to finish: 2 out of 3 new replicas have been updated...
Waiting for deployment "web" rollout to finish: 2 out of 3 new replicas have been updated...
Waiting for deployment "web" rollout to finish: 1 old replicas are pending termination...
Waiting for deployment "web" rollout to finish: 1 old replicas are pending termination...
Waiting for deployment "web" rollout to finish: 1 old replicas are pending termination...
Waiting for deployment "web" rollout to finish: 1 old replicas are pending termination...
deployment "web" successfully rolled out
```

`kubectl rollout status` は、入れ替えが終わるまで進み具合を表示し、終わると終了する。新しい Pod が 1 つずつ増えて、古い Pod が減っていく様子が読める。

更新のあとの ReplicaSet は 2 つある。古い ReplicaSet は、Pod が 0 になって残っている。

```console
$ kubectl get replicasets
NAME             DESIRED   CURRENT   READY   AGE
web-689b9bdbdd   3         3         3       1s
web-6f9bcdc979   0         0         0       2s
```

イメージなどのように、`spec.template` が変わったときだけ、新しい ReplicaSet が作られる。`replicas` の変更は既存の ReplicaSet の数を変えるだけである。

## `maxSurge` / `maxUnavailable`: 入れ替えの速さを決める

入れ替えの進め方は `spec.strategy` で決まる。`type` の既定は `RollingUpdate` で、`maxSurge` と `maxUnavailable` で、入れ替え中の Pod の数に余裕を持たせる。

| キー | 意味 | 既定値 |
|---|---|---|
| `maxSurge` | 望ましい数を超えて、同時に作ってよい Pod の数 | 25% |
| `maxUnavailable` | 同時に利用できなくなってよい Pod の数 | 25% |

割合は Pod の数に直される。`maxSurge` は切り上げ、`maxUnavailable` は切り下げである。Pod が 3 つなら、`maxSurge` は 1、`maxUnavailable` は 0 になる。そのため、先に新しい Pod を 1 つ増やし、準備ができてから古い Pod を 1 つ減らす、という順で進む。更新の途中の出力に出る「1 out of 3 new replicas have been updated」は、この順で、更新済みの新しい Pod が 1 つ、2 つと増えていく様子を表している。

`type` を `Recreate` にすると、古い Pod をすべて止めてから、新しい Pod を作る。停止時間は出るが、新旧のバージョンが同時に動いてはならないアプリケーションには、この方式を使う。

## `kubectl rollout history`: 履歴を見る

`kubectl rollout history` は、リビジョンの一覧を出す。`CHANGE-CAUSE` には、更新の理由を残せる。理由は Deployment の `kubernetes.io/change-cause` アノテーションで付ける。

```console
$ kubectl rollout history deployment/web
deployment.apps/web
REVISION  CHANGE-CAUSE
1         <none>
2         <none>
$ kubectl annotate deployment/web kubernetes.io/change-cause='nginx を 1.29 に更新'
deployment.apps/web annotated
$ kubectl rollout history deployment/web
deployment.apps/web
REVISION  CHANGE-CAUSE
1         <none>
2         nginx を 1.29 に更新
```

付けた理由はそのとき最新のリビジョンの `CHANGE-CAUSE` になる。更新するたびに付け直さないと、新しいリビジョンにも前の理由がそのまま付く。リビジョンの中身は `--revision` で見られる。

```console
$ kubectl rollout history deployment/web --revision=1 | head -n 8
deployment.apps/web with revision #1
Pod Template:
  Labels:	app=web
	pod-template-hash=6f9bcdc979
  Containers:
   nginx:
    Image:	nginx:1.28
    Port:	<none>
```

## 更新が止まったときは

存在しないイメージを指定して、更新を失敗させてみる。

```console
$ kubectl set image deployment/web nginx=nginx:no-such-tag
deployment.apps/web image updated
$ kubectl annotate deployment/web kubernetes.io/change-cause='存在しないタグを指定' --overwrite
deployment.apps/web annotated
$ kubectl rollout status deployment/web --timeout=20s
Waiting for deployment "web" rollout to finish: 1 out of 3 new replicas have been updated...
error: timed out waiting for the condition
$ kubectl get pods
NAME                   READY   STATUS             RESTARTS   AGE
web-689b9bdbdd-4ktpc   1/1     Running            0          21s
web-689b9bdbdd-gj49f   1/1     Running            0          21s
web-689b9bdbdd-jbcfc   1/1     Running            0          21s
web-bd94b4874-wd7j7    0/1     ImagePullBackOff   0          20s
```

新しい Pod はイメージを取得できず、`ImagePullBackOff` で止まっている。`kubectl rollout status` は、期限を過ぎてエラーで終わった。古い Pod 3 つは、`Running` のまま残っている。既定では `maxUnavailable` が 0 なので、新しい Pod が準備できないうちは古い Pod を止めず、更新が止まっても、3 つの Pod は応答しつづける。

前のバージョンに戻すには、`kubectl rollout undo` を使う。

```console
$ kubectl rollout undo deployment/web
deployment.apps/web rolled back
$ kubectl rollout status deployment/web
deployment "web" successfully rolled out
$ kubectl rollout history deployment/web
deployment.apps/web
REVISION  CHANGE-CAUSE
1         <none>
3         存在しないタグを指定
4         nginx を 1.29 に更新
```

`undo` は、直前のリビジョンの `template` を、新しいリビジョンとして適用する。履歴には、巻き戻した先のリビジョンが、新しい番号で現れる。ここではリビジョン 2 が 4 になり、リビジョン 2 の理由もそのまま付いている。`--to-revision` を付けると、戻す先のリビジョンを選べる。

## `kubectl rollout restart` / `pause`: そのほかの操作

`kubectl rollout restart` は、`template` のアノテーションに再起動の時刻を書き込んで、イメージなどはそのままで、Pod を入れ替える。設定を読み直させたいときに使う。入れ替えが終わった直後は、古い Pod が `Terminating` や `Completed` の状態で、しばらく一覧に残る。

```console
$ kubectl rollout restart deployment/web
deployment.apps/web restarted
$ kubectl get pods
NAME                   READY   STATUS        RESTARTS   AGE
web-689b9bdbdd-4ktpc   0/1     Completed     0          23s
web-689b9bdbdd-jbcfc   1/1     Terminating   0          23s
web-7f4766d6df-7cw9l   1/1     Running       0          1s
web-7f4766d6df-nxcjq   1/1     Running       0          1s
web-7f4766d6df-sl47t   1/1     Running       0          2s
```

`kubectl rollout pause` は、更新を一時停止する。停止中に `template` を何度か変更し、`kubectl rollout resume` で、まとめて 1 回の更新として反映できる。

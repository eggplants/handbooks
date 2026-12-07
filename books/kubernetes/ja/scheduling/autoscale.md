# `kubectl autoscale`: 負荷に応じて Pod を増やす

昼間はアクセスが多く、夜は少ない。Pod の数を、ピークに合わせて固定すると、夜は無駄になる。平均に合わせると、ピークで足りなくなる。HorizontalPodAutoscaler（HPA）は、Pod の CPU の使用率を測って、Pod の数を自動で増減させる。

## `kubectl top`: 使用量を見る

HPA は使用量を、metrics-server から受け取る。k3s は metrics-server を最初から入れている。metrics-server が測った値は、`kubectl top` で見られる。

```console
$ kubectl top nodes
NAME    CPU(cores)   CPU(%)   MEMORY(bytes)   MEMORY(%)
node1   253m         3%       834Mi           5%
$ kubectl top pods --namespace kube-system
NAME                                      CPU(cores)   MEMORY(bytes)
coredns-577d995dff-88n5h                  3m           14Mi
local-path-provisioner-56c6584955-t8ck5   1m           9Mi
metrics-server-778c4649b4-6zdkj           6m           21Mi
svclb-traefik-0468dc76-4vt8n              0m           0Mi
traefik-68df944ff7-lkx5q                  1m           24Mi
```

CPU の `m` は千分の一コア（`250m` は 0.25 コア）、メモリの `Mi` は 2 の累乗の単位で、Mi は 1024 × 1024 バイトである。

## `kubectl autoscale`: HPA を作る

HPA は使用率を、Pod の `requests` に対する割合で計算する。そのため、対象の Pod には、`requests` が書かれていなければならない。HPA の対象にする Deployment を作る。nginx の Pod に `cpu: 20m` を要求している。

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:1.29
          resources:
            requests:
              cpu: 20m
            limits:
              cpu: 100m
```

`replicas` は書かない。HPA が数を決めるので、書くと `kubectl apply` のたびに、HPA が決めた数が上書きされる（[「書いていないフィールドの扱い」](../manifest/apply.md)）。

```console
$ kubectl apply -f web.yaml
deployment.apps/web created
$ kubectl expose deployment web --port=80
service/web exposed
$ kubectl autoscale deployment web --cpu=50% --min=1 --max=4
horizontalpodautoscaler.autoscaling/web autoscaled
$ kubectl get hpa web
NAME   REFERENCE        TARGETS        MINPODS   MAXPODS   REPLICAS   AGE
web    Deployment/web   cpu: 25%/50%   1         4         1          30s
```

`--cpu=50%` は Pod の CPU の平均使用率を、`requests` の 50% に保つ、という目標である。`--min` と `--max` は Pod の数の下限と上限である。`TARGETS` の `cpu: 現在の使用率/目標` は現在値と目標を並べたものになる。作った直後や、metrics-server が測るまでは、`<unknown>` と出る。

## 負荷をかけて、増えるのを見る

`web` に、続けてリクエストを送る Pod を 2 つ動かして、負荷をかける。

```console
$ kubectl create deployment load --image=busybox:1.37 --replicas=2 -- sh -c 'while true; do wget -q -O- http://web > /dev/null; done'
deployment.apps/load created
$ kubectl get hpa web -w
NAME   REFERENCE        TARGETS        MINPODS   MAXPODS   REPLICAS   AGE
web    Deployment/web   cpu: 25%/50%   1         4         1          30s
web    Deployment/web   cpu: 0%/50%    1         4         1          45s
web    Deployment/web   cpu: 460%/50%   1         4         1          60s
web    Deployment/web   cpu: 500%/50%   1         4         4          75s
web    Deployment/web   cpu: 220%/50%   1         4         4          90s
```

使用率が目標の 50% を大きく超えたので、HPA が Pod の数を増やした。`REPLICAS` が、`--max` の 4 に達している。使用率は、Pod が増えると、平均が下がっていく。

```console
$ kubectl get pods -l app=web
NAME                   READY   STATUS    RESTARTS   AGE
web-7cc58d5bc8-frbcg   1/1     Running   0          45s
web-7cc58d5bc8-h82pf   1/1     Running   0          45s
web-7cc58d5bc8-lrvkv   1/1     Running   0          45s
web-7cc58d5bc8-thsh8   1/1     Running   0          106s
$ kubectl top pods
NAME                    CPU(cores)   MEMORY(bytes)
load-75689bcdf5-nzdt9   914m         7Mi
load-75689bcdf5-zv64q   889m         7Mi
web-7cc58d5bc8-frbcg    26m          8Mi
web-7cc58d5bc8-h82pf    35m          8Mi
web-7cc58d5bc8-lrvkv    34m          8Mi
web-7cc58d5bc8-thsh8    25m          10Mi
```

HPA が決める Pod の数は、おおよそ「現在の数 × 現在の使用率 ÷ 目標」を切り上げた値である。Pod が 1 つで、使用率が目標 50% の 8 倍の 400% なら、1 × 400 ÷ 50 = 8 個が必要という計算になるが、`--max` の 4 で打ち止めになる。

## 減るときは、ゆっくり

負荷が下がっても、Pod の数はすぐには減らない。HPA は直近の一定の期間の推奨値のうちの最大を使って、Pod の数を減らす。この期間の既定値は 300 秒（5 分）で、`spec.behavior.scaleDown.stabilizationWindowSeconds` で変えられる。短時間の負荷の揺れで、Pod の数が上下するのを防ぐためである。

```console
$ kubectl explain horizontalpodautoscaler.spec.behavior.scaleDown.stabilizationWindowSeconds | sed -n '/^DESCRIPTION/,$p'
DESCRIPTION:
    stabilizationWindowSeconds is the number of seconds for which past
    recommendations should be considered while scaling up or scaling down.
    StabilizationWindowSeconds must be greater than or equal to zero and less
    than or equal to 3600 (one hour). If not set, use the default values: - For
    scale up: 0 (i.e. no stabilization is done). - For scale down: 300 (i.e. the
    stabilization window is 300 seconds long).
```

HPA を消すには、`kubectl delete hpa web` を実行する。Deployment の Pod の数は、そのときの数のまま残る。

# ラベルとセレクター

クラスターにリソースが増えると、「web の Pod だけ」「本番のものだけ」と選びたくなる。名前はリソースに 1 つずつ付くので、複数をまとめて選べない。Deployment が作る Pod の名前も、ランダムな文字列を含む。Kubernetes はリソースに付けたラベルで選ぶ。

## ラベルを付ける

ラベルはリソースの `metadata.labels` に書く、キーと値の組である。Pod を 4 つ作り、それぞれにラベルを付ける。

```console
$ kubectl run web1 --image=nginx:1.29 --labels=app=web,tier=front
pod/web1 created
$ kubectl run web2 --image=nginx:1.29 --labels=app=web,tier=front
pod/web2 created
$ kubectl run api1 --image=nginx:1.29 --labels=app=api,tier=back
pod/api1 created
$ kubectl run db1 --image=nginx:1.29 --labels=app=db,tier=back
pod/db1 created
$ kubectl get pods --show-labels
NAME   READY   STATUS    RESTARTS   AGE   LABELS
api1   1/1     Running   0          1s    app=api,tier=back
db1    1/1     Running   0          1s    app=db,tier=back
web1   1/1     Running   0          1s    app=web,tier=front
web2   1/1     Running   0          1s    app=web,tier=front
```

`--show-labels` は、ラベルをすべて表示する。特定のラベルだけを列にしたいときは、`-L` にキーを渡す。

```console
$ kubectl get pods -L app,tier
NAME   READY   STATUS    RESTARTS   AGE   APP   TIER
api1   1/1     Running   0          1s    api   back
db1    1/1     Running   0          1s    db    back
web1   1/1     Running   0          1s    web   front
web2   1/1     Running   0          1s    web   front
```

ラベルのキーは名前だけか、`prefix/name` の形で書く。名前は 63 文字以内で、英数字で始まり、英数字で終わる。途中には `-`、`_`、`.` を使える。値も 63 文字以内で、同じ規則に従う。接頭辞は DNS のサブドメインの形で、253 文字以内である。`kubernetes.io/` と `k8s.io/` で始まる接頭辞は、Kubernetes の中核が使うために予約されている。

`app.kubernetes.io/` は予約の対象外で、ラベルのキーに使うことが推奨されている接頭辞である。`app.kubernetes.io/name` のような名前がある。複数のツールが同じリソースを調べるときに、同じ意味で読めるようにするためである。

## `-l`: ラベルで選ぶ

`kubectl get -l` は、ラベルの条件に合うものだけを出す。

```console
$ kubectl get pods -l app=web
NAME   READY   STATUS    RESTARTS   AGE
web1   1/1     Running   0          1s
web2   1/1     Running   0          1s
$ kubectl get pods -l tier=back
NAME   READY   STATUS    RESTARTS   AGE
api1   1/1     Running   0          1s
db1    1/1     Running   0          1s
```

条件は次の形で書ける。

| 書き方 | 意味 |
|---|---|
| `app=web` | `app` の値が `web` |
| `app!=web` | `app` の値が `web` ではない、または `app` がない |
| `app in (web,api)` | `app` の値が `web` か `api` |
| `app notin (web,api)` | `app` の値が `web` でも `api` でもない、または `app` がない |
| `app` | `app` というラベルがある |
| `!app` | `app` というラベルがない |

コンマで区切ると、すべての条件を満たすものを選ぶ。

```console
$ kubectl get pods -l 'app in (web,api),tier=front'
NAME   READY   STATUS    RESTARTS   AGE
web1   1/1     Running   0          1s
web2   1/1     Running   0          1s
```

`-l` は、`kubectl delete` や `kubectl logs` のような、ほかの操作にも使える。たとえば `kubectl delete pods -l tier=back` で、`tier=back` の Pod をまとめて消せる。

## `kubectl label`: ラベルを付け替える

すでにあるリソースのラベルは、`kubectl label` で変える。新しいキーを足すときは、`キー=値` を渡す。値を変えるときは `--overwrite` が要る。キーを消すときは、キーの後ろに `-` を付ける。

```console
$ kubectl label pod web1 env=prod
pod/web1 labeled
$ kubectl label pod web1 env=staging --overwrite
pod/web1 labeled
$ kubectl label pod web1 env-
pod/web1 unlabeled
```

## セレクターで、リソースをつなぐ

ラベルは、リソースがほかのリソースを選ぶときにも使われる。Service は届け先の Pod を、`spec.selector` のラベルで選ぶ。Deployment も、自分が管理する Pod を `spec.selector` で選ぶ。このとき、作る Pod のひな形（`template`）のラベルが Deployment の `selector` に合っていなければならない。一致しないと、Deployment は作った Pod を自分のものと認識できないので、作ること自体が拒否される。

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
        app: frontend
    spec:
      containers:
        - name: nginx
          image: nginx:1.29
```

```console
$ kubectl apply -f bad.yaml
The Deployment "web" is invalid: spec.template.metadata.labels: Invalid value: {"app":"frontend"}: `selector` does not match template `labels`
```

Deployment などの `selector` では `matchLabels` のほかに、`matchExpressions` で、`In`、`NotIn`、`Exists`、`DoesNotExist` の演算子を使った条件も書ける。

```yaml
selector:
  matchExpressions:
    - key: tier
      operator: In
      values: [front, back]
```

## ラベルを付け替えて、Pod を切り離す

調べたい Pod が一つだけ変な動きをするとき、その Pod を消さずに、Service と Deployment から切り離して調べたいことがある。Pod の `app` ラベルを別の値に変えると、切り離せる。

```console
$ kubectl delete pod web1 web2 api1 db1
pod "web1" deleted from default namespace
pod "web2" deleted from default namespace
pod "api1" deleted from default namespace
pod "db1" deleted from default namespace
$ kubectl create deployment web --image=nginx:1.29 --replicas=3
deployment.apps/web created
$ kubectl expose deployment web --port=80
service/web exposed
$ kubectl label pod/web-689b9bdbdd-fcwvk app=debug --overwrite
pod/web-689b9bdbdd-fcwvk labeled
$ kubectl get pods --show-labels
NAME                   READY   STATUS              RESTARTS   AGE   LABELS
web-689b9bdbdd-dgzkw   0/1     ContainerCreating   0          0s    app=web,pod-template-hash=689b9bdbdd
web-689b9bdbdd-fcwvk   1/1     Running             0          1s    app=debug,pod-template-hash=689b9bdbdd
web-689b9bdbdd-n2v49   1/1     Running             0          1s    app=web,pod-template-hash=689b9bdbdd
web-689b9bdbdd-v7gd4   1/1     Running             0          1s    app=web,pod-template-hash=689b9bdbdd
```

ReplicaSet は、`app=web` の Pod が 2 つに減ったと判断して、新しい Pod を作った。ラベルを変えた Pod は削除されずに残り、Service の届け先からも外れている。

```console
$ kubectl get endpointslices -l kubernetes.io/service-name=web
NAME        ADDRESSTYPE   PORTS   ENDPOINTS                          AGE
web-kt2zl   IPv4          80      10.42.0.43,10.42.0.44,10.42.0.45   1s
```

新しい Pod が準備できたあとの `ENDPOINTS` には、`app=web` の Pod 3 つの IP アドレスだけが並び、`app=debug` に変えた Pod の IP アドレスは含まれない。調べ終わったら、その Pod を `kubectl delete` で消す。

## アノテーション

ラベルに似たものに、アノテーションがある。`metadata.annotations` に、キーと値で書く。ラベルと違い、セレクターには使えず、値に長い文字列も書ける。リソースに、ツールや人が読むための付加情報を残すために使う。

```console
$ kubectl annotate pod/web-689b9bdbdd-fcwvk description='ラベルを変えて切り離した Pod'
pod/web-689b9bdbdd-fcwvk annotated
$ kubectl get pod/web-689b9bdbdd-fcwvk -o jsonpath='{.metadata.annotations}'
{"description":"ラベルを変えて切り離した Pod"}
```

# ConfigMap: 設定を Pod の外に置く

ConfigMap はキーと値の組を保存するリソースである。値は文字列で、1 つの ConfigMap の大きさは、合計で 1 MiB までである。大きなファイルや、機密の値を置く場所ではない。

## ConfigMap を作る

`kubectl create configmap` で、値をコマンドラインから渡して作れる。

```console
$ kubectl create configmap app-config --from-literal=LOG_LEVEL=debug --from-literal=GREETING=hello
configmap/app-config created
$ kubectl get configmap app-config -o yaml
apiVersion: v1
data:
  GREETING: hello
  LOG_LEVEL: debug
kind: ConfigMap
metadata:
  creationTimestamp: "2026-12-07T01:25:33Z"
  name: app-config
  namespace: default
  resourceVersion: "6266"
  uid: c411f211-6131-4a39-b518-7d15cac14fa1
```

ファイルから作るには、`--from-file` を使う。ファイルの名前がキー、ファイルの中身が値になる。

```console
$ echo '<h1>hello from ConfigMap</h1>' > index.html
$ kubectl create configmap web-content --from-file=index.html
configmap/web-content created
$ kubectl describe configmap web-content
Name:         web-content
Namespace:    default
Labels:       <none>
Annotations:  <none>

Data
====
index.html:
----
<h1>hello from ConfigMap</h1>



BinaryData
====

Events:  <none>
```

`KEY=VALUE` の形で書いたファイルの全行を、キーと値に分けたいときは、`--from-env-file` を使う。マニフェストで書くなら、`data` にキーと値を並べる。

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  LOG_LEVEL: debug
  GREETING: hello
```

## 環境変数として渡す

ConfigMap のキーすべてを、環境変数にするには、`envFrom` に `configMapRef` を書く。一部のキーだけを、別の名前の環境変数にするなら、`env` の `valueFrom.configMapKeyRef` を使う。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: env-pod
spec:
  restartPolicy: Never
  containers:
    - name: app
      image: busybox:1.37
      command: [sh, -c, "env | sort | grep -E '^(LOG_LEVEL|MESSAGE)='"]
      envFrom:
        - configMapRef:
            name: app-config
      env:
        - name: MESSAGE
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: GREETING
```

```console
$ kubectl apply -f env-pod.yaml
pod/env-pod created
$ kubectl logs env-pod
LOG_LEVEL=debug
MESSAGE=hello
```

`LOG_LEVEL` は、`envFrom` から、キーの名前のまま渡された。`MESSAGE` は、`GREETING` のキーの値を、別の名前で渡したものである。

## ファイルとして渡す

ConfigMap を、`volumes` に書いて、コンテナにマウントすると、キーがファイルになる。nginx が公開する `index.html` を、ConfigMap から渡す。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
spec:
  containers:
    - name: nginx
      image: nginx:1.29
      volumeMounts:
        - name: content
          mountPath: /usr/share/nginx/html
  volumes:
    - name: content
      configMap:
        name: web-content
```

```console
$ kubectl apply -f web-pod.yaml
pod/web created
$ kubectl exec web -- ls -l /usr/share/nginx/html
total 0
lrwxrwxrwx 1 root root 17 Dec  7 01:25 index.html -> ..data/index.html
$ kubectl exec web -- curl -s http://localhost
<h1>hello from ConfigMap</h1>
```

マウントしたディレクトリには、`web-content` のキー `index.html` がファイルとして入っている。ファイルは、`..data` ディレクトリの中の実体へのシンボリックリンクで、kubelet が更新するときは、このリンクを差し替える。マウント先のディレクトリの元の中身は、隠れて見えなくなる。一部のファイルだけを置きたいときは、`volumeMounts` に `subPath` を指定して、ファイル 1 つだけをマウントする。

## ConfigMap を変えたとき

ConfigMap を書き換えたとき、Pod に渡った値はどうなるのか。環境変数と、ファイルで、違う。書き換えたあと、kubelet が反映するのを 90 秒ほど待ってから、ファイルを読み直す。

```console
$ kubectl patch configmap web-content -p '{"data":{"index.html":"<h1>updated</h1>\n"}}'
configmap/web-content patched
$ kubectl patch configmap app-config -p '{"data":{"LOG_LEVEL":"info"}}'
configmap/app-config patched
$ kubectl exec web -- cat /usr/share/nginx/html/index.html
<h1>updated</h1>
```

ボリュームでマウントしたファイルは、しばらくすると、新しい値に変わる。kubelet が ConfigMap を定期的に確かめるので、反映には最大で 1 分前後かかる。環境変数はコンテナを起動するときに決まるので、変わらない。Pod を作り直すまで、古い値のままである。`subPath` でマウントしたファイルも、更新されない。

```console
$ kubectl delete pod env-pod
pod "env-pod" deleted from default namespace
$ kubectl apply -f env-pod.yaml
pod/env-pod created
$ kubectl logs env-pod
LOG_LEVEL=info
MESSAGE=hello
```

Pod を作り直すと、環境変数が `info` に変わった。ConfigMap を変えたことを、環境変数で受けるアプリケーションに伝えるには、Deployment なら `kubectl rollout restart` で Pod を入れ替える。

## `immutable`: 変更できなくする

`immutable: true` を書くと、ConfigMap の `data` を、あとから変更できなくなる。誤って変更して、全 Pod に広がるのを防ぐ。変更したいときは、新しい名前で作り直す。

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config-v1
immutable: true
data:
  LOG_LEVEL: debug
```

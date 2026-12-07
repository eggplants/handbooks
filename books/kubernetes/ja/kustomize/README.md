# Kustomize: ベースとオーバーレイ

開発用と本番用で、ほぼ同じ Deployment を使いたい。違うのは、名前空間、Pod の数、イメージのタグくらいである。マニフェストを環境ごとにコピーすると、共通の部分を直すときに、すべてのコピーを直すことになる。テンプレートにして値を差し込む方法もあるが、元のマニフェストがそのままでは読めなくなる。

Kustomize は、元のマニフェスト（ベース）はそのままにして、環境ごとの差分（オーバーレイ）だけを別に書き、重ねて、完成したマニフェストを作る。テンプレートの記法はなく、ベースはふつうのマニフェストのままで、`kubectl apply -k base` で、そのまま反映できる。Kustomize は `kubectl` に組み込まれている（バージョンは `kubectl version --client` の `Kustomize Version`）。

![ベースにオーバーレイの差分を重ねて、完成したマニフェストを作る](../images/kustomize-flow.svg)

## ベースを書く

ベースのディレクトリに、マニフェストと、`kustomization.yaml` を置く。`kustomization.yaml` が、ベースに含めるリソースを一覧にする。`configMapGenerator` は、ConfigMap を、リテラルや、ファイルから作る。

```text
.
├── base
│   ├── deployment.yaml
│   ├── kustomization.yaml
│   └── service.yaml
└── overlays
    ├── dev
    │   ├── kustomization.yaml
    │   └── namespace.yaml
    └── prod
        ├── kustomization.yaml
        ├── namespace.yaml
        └── resources-patch.yaml
```

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 1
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
          image: nginx:1.28
          envFrom:
            - configMapRef:
                name: app-config
```

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  selector:
    app: web
  ports:
    - port: 80
```

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - deployment.yaml
  - service.yaml
configMapGenerator:
  - name: app-config
    literals:
      - LOG_LEVEL=info
```

`kubectl kustomize` は、ディレクトリの `kustomization.yaml` を読んで、完成したマニフェストを、標準出力に出す。クラスターには何もしない。

```console
$ kubectl kustomize base
apiVersion: v1
data:
  LOG_LEVEL: info
kind: ConfigMap
metadata:
  name: app-config-hf678c7m2b
---
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  ports:
  - port: 80
  selector:
    app: web
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 1
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
      - envFrom:
        - configMapRef:
            name: app-config-hf678c7m2b
        image: nginx:1.28
        name: nginx
```

`ConfigMap` の名前の末尾に、内容から計算したハッシュが付いた。Deployment の `configMapRef` の名前もハッシュ付きの名前に書き換えられている。ConfigMap の内容を変えると、名前が変わるので、Deployment の `template` も変わり、Pod が入れ替わる。[「ConfigMap: 設定を Pod の外に置く」](../config/configmap.md)で見た、ConfigMap を変えても環境変数が更新されない問題を、この仕組みで解決できる。

## オーバーレイで差分を重ねる

開発用の差分は名前空間と `LOG_LEVEL` の値である。`resources` に、ベースへのパスを書いて、重ねる。名前空間のマニフェストも同じ `kustomization.yaml` で作る。

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: dev
```

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: dev
resources:
  - ../../base
  - namespace.yaml
configMapGenerator:
  - name: app-config
    behavior: merge
    literals:
      - LOG_LEVEL=debug
```

本番用の差分は名前空間に加え、名前の接頭辞、ラベル、イメージのタグ、Pod の数、`requests` の追加である。`requests` のような、細かい書き換えはパッチのファイルに、変えたい部分だけを書く。

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: prod
```

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  template:
    spec:
      containers:
        - name: nginx
          resources:
            requests:
              cpu: 50m
```

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: prod
namePrefix: prod-
labels:
  - pairs:
      env: prod
resources:
  - ../../base
  - namespace.yaml
images:
  - name: nginx
    newTag: "1.29"
replicas:
  - name: web
    count: 3
patches:
  - path: resources-patch.yaml
```

| キー | 内容 |
|---|---|
| `namespace` | 名前空間に属するリソースの名前空間を設定する |
| `namePrefix` / `nameSuffix` | `Namespace` 以外のリソースの名前に、接頭辞や接尾辞を付ける。参照している名前も書き換える |
| `labels` | すべてのリソースに、ラベルを付ける |
| `images` | イメージの名前やタグを書き換える。`name` は元のイメージの名前 |
| `replicas` | Deployment などの `replicas` を書き換える |
| `patches` | パッチを重ねる。ファイルに、変えたい部分だけを書く |
| `configMapGenerator` / `secretGenerator` | ConfigMap や Secret を作る。`behavior: merge` は、ベースの ConfigMap に値を重ね、同じキーはオーバーレイの値を優先する |

オーバーレイを `kubectl kustomize` に渡して、完成した形を確かめる。

```console
$ kubectl kustomize overlays/prod
apiVersion: v1
kind: Namespace
metadata:
  labels:
    env: prod
  name: prod
---
apiVersion: v1
data:
  LOG_LEVEL: info
kind: ConfigMap
metadata:
  labels:
    env: prod
  name: prod-app-config-hf678c7m2b
  namespace: prod
---
apiVersion: v1
kind: Service
metadata:
  labels:
    env: prod
  name: prod-web
  namespace: prod
spec:
  ports:
  - port: 80
  selector:
    app: web
---
apiVersion: apps/v1
kind: Deployment
metadata:
  labels:
    env: prod
  name: prod-web
  namespace: prod
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
      - envFrom:
        - configMapRef:
            name: prod-app-config-hf678c7m2b
        image: nginx:1.29
        name: nginx
        resources:
          requests:
            cpu: 50m
```

名前に `prod-` が付き、`replicas` が 3、イメージのタグが 1.29 になり、`requests` が足されている。ConfigMap の `LOG_LEVEL` はベースの `info` のままである。

## `kubectl apply -k`: 反映する

`kubectl apply -k ディレクトリ` で、完成したマニフェストを、そのまま反映できる。`kubectl diff -k` で、反映の前に差分を見られる。

```console
$ kubectl apply -k overlays/dev
namespace/dev created
configmap/app-config-47668c6k28 created
service/web created
deployment.apps/web created
$ kubectl apply -k overlays/prod
namespace/prod created
configmap/prod-app-config-hf678c7m2b created
service/prod-web created
deployment.apps/prod-web created
$ kubectl get deployments,configmaps --namespace dev
NAME                  READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/web   1/1     1            1           1s

NAME                              DATA   AGE
configmap/app-config-47668c6k28   1      1s
configmap/kube-root-ca.crt        1      1s
$ kubectl get configmaps --namespace dev --output jsonpath='{.items[*].data.LOG_LEVEL}{"\n"}'
debug
$ kubectl get deployments,configmaps --namespace prod
NAME                       READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/prod-web   3/3     3            3           1s

NAME                                   DATA   AGE
configmap/kube-root-ca.crt             1      1s
configmap/prod-app-config-hf678c7m2b   1      1s
```

`dev` と `prod` の名前空間に、ベースから作った別々の Deployment ができた。`dev` の ConfigMap の `LOG_LEVEL` はオーバーレイで重ねた `debug` になっている。

## ConfigMap の内容を変えると、Pod が入れ替わる

`dev` の `LOG_LEVEL` を変えて、もう一度反映する。

```console
$ sed -i 's/LOG_LEVEL=debug/LOG_LEVEL=trace/' overlays/dev/kustomization.yaml
$ kubectl apply -k overlays/dev
namespace/dev unchanged
configmap/app-config-mb457d26b5 created
service/web unchanged
deployment.apps/web configured
$ kubectl get configmaps --namespace dev
NAME                    DATA   AGE
app-config-47668c6k28   1      1s
app-config-mb457d26b5   1      0s
kube-root-ca.crt        1      1s
$ kubectl rollout history deployment/web --namespace dev
deployment.apps/web
REVISION  CHANGE-CAUSE
1         <none>
2         <none>
```

新しいハッシュの ConfigMap ができて、Deployment が更新された。古い ConfigMap は残る。`kubectl apply -k` は、使われなくなったリソースを、削除しない。不要になったものは別に消す。

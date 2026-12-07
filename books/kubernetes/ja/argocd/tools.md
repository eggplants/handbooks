# Helm と Kustomize と App of Apps と ApplicationSet

ここまでは、Git のリポジトリに、そのまま使えるマニフェストを置いてきた。実際には、Helm のチャートや、Kustomize のベースとオーバーレイで書いたものを、同期したいことが多い。Argo CD はディレクトリの中身を調べて、Helm と Kustomize を自動で展開する。Application が増えたときは、App of Apps と ApplicationSet で、作り方をまとめられる。

## Helm のチャートを同期する

Helm のチャートはチャートのリポジトリ（HTTP や OCI）から、直接入れられる。`source` に、チャートのリポジトリと、`chart`、`targetRevision`（チャートのバージョン）を書く。値は `helm.valuesObject` に書く。

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: podinfo
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://stefanprodan.github.io/podinfo
    chart: podinfo
    targetRevision: 6.17.0
    helm:
      valuesObject:
        replicaCount: 2
  destination:
    server: https://kubernetes.default.svc
    namespace: podinfo
  syncPolicy:
    automated: {}
    syncOptions:
      - CreateNamespace=true
```

```console
$ kubectl apply -f podinfo-app.yaml
application.argoproj.io/podinfo created
$ argocd app get podinfo | grep -E 'Sync Status|Health Status'
Sync Status:        Synced to 6.17.0
Health Status:      Progressing
$ kubectl get deployment podinfo --namespace podinfo
NAME      READY   UP-TO-DATE   AVAILABLE   AGE
podinfo   2/2     2            2           12s
```

Git のリポジトリに、チャートのディレクトリを置いた場合は、`path` でそのディレクトリを指す。`Chart.yaml` があれば、Helm のチャートとして展開される。値は `helm.valueFiles` で、リポジトリの中の値のファイルを指す方法もある。

Argo CD はチャートを `helm template` で展開して、できたマニフェストを反映する。`helm install` は使わないので、Helm のリリースは作られない。

```console
$ helm list --namespace podinfo
NAME	NAMESPACE	REVISION	UPDATED	STATUS	CHART	APP VERSION
```

`helm list` には何も出ない。`helm upgrade` や `helm rollback` で、この Application を操作することはできない。変更は Application の `helm.valuesObject` に書いて、そのマニフェストを Git で管理するのが、GitOps の流れである。`argocd app set` は試すための手段で、Git のマニフェストとは食い違う。

```console
$ argocd app set podinfo --helm-set replicaCount=3
$ kubectl get deployment podinfo --namespace podinfo
NAME      READY   UP-TO-DATE   AVAILABLE   AGE
podinfo   3/3     3            3           15s
```

## Kustomize を同期する

`path` に指したディレクトリに、`kustomization.yaml` があれば、Argo CD は Kustomize で展開する。`kubectl apply -k` と同じ形式のベースとオーバーレイを、そのまま使える。リポジトリに、ベースと、本番用のオーバーレイを置く。

```console
$ git clone http://192.168.100.30:3000/alice/config.git
Cloning into 'config'...
warning: You appear to have cloned an empty repository.
$ mkdir -p config/kustomize/base config/kustomize/overlays/prod
```

リポジトリの `kustomize/base/deployment.yaml`、`kustomize/base/kustomization.yaml`、`kustomize/overlays/prod/kustomization.yaml` には、次の 3 つを書く。

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: shop
spec:
  replicas: 1
  selector:
    matchLabels:
      app: shop
  template:
    metadata:
      labels:
        app: shop
    spec:
      containers:
        - name: nginx
          image: nginx:1.28
```

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - deployment.yaml
```

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - ../../base
images:
  - name: nginx
    newTag: "1.29"
replicas:
  - name: shop
    count: 2
```

Application はリポジトリの外の `shop-app.yaml` に書く。

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: shop
  namespace: argocd
spec:
  project: default
  source:
    repoURL: http://192.168.100.30:3000/alice/config.git
    targetRevision: main
    path: kustomize/overlays/prod
  destination:
    server: https://kubernetes.default.svc
    namespace: shop
  syncPolicy:
    automated: {}
    syncOptions:
      - CreateNamespace=true
```

```console
$ git -C config add kustomize
$ git -C config commit -m "Add the shop kustomization"
[main (root-commit) 5eed902] Add the shop kustomization
 3 files changed, 31 insertions(+)
 create mode 100644 kustomize/base/deployment.yaml
 create mode 100644 kustomize/base/kustomization.yaml
 create mode 100644 kustomize/overlays/prod/kustomization.yaml
$ git -C config push -u origin main
remote: . Processing 1 references
remote: Processed 1 references in total
To http://192.168.100.30:3000/alice/config.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
$ kubectl apply -f shop-app.yaml
application.argoproj.io/shop created
$ kubectl get application shop --namespace argocd -o jsonpath='{.status.sourceType}{"\n"}'
Kustomize
$ kubectl get deployment shop --namespace shop -o wide
NAME   READY   UP-TO-DATE   AVAILABLE   AGE   CONTAINERS   IMAGES       SELECTOR
shop   2/2     2            2           0s    nginx        nginx:1.29   app=shop
```

`sourceType` が `Kustomize` で、オーバーレイの内容（`replicas` が 2、イメージが `nginx:1.29`）が、反映された。

## App of Apps: Application を Application で作る

Application が増えると、Application を一つずつ `kubectl apply` するのも、手間になる。Application のマニフェストも Git に置いて、それを同期する Application を一つ作る構成を、App of Apps と呼ぶ。親の Application が子の Application を、リソースとして作る。

リポジトリの `apps` ディレクトリに、子の Application のマニフェストを置く。

```console
$ mkdir -p config/apps config/api
```

リポジトリの `api/deployment.yaml`、子の Application の `apps/api.yaml`、親の `root-app.yaml`（リポジトリの外）を、次のように書く。

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 1
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      containers:
        - name: nginx
          image: nginx:1.29
```

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: api
  namespace: argocd
spec:
  project: default
  source:
    repoURL: http://192.168.100.30:3000/alice/config.git
    targetRevision: main
    path: api
  destination:
    server: https://kubernetes.default.svc
    namespace: api
  syncPolicy:
    automated: {}
    syncOptions:
      - CreateNamespace=true
```

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: root
  namespace: argocd
spec:
  project: default
  source:
    repoURL: http://192.168.100.30:3000/alice/config.git
    targetRevision: main
    path: apps
  destination:
    server: https://kubernetes.default.svc
    namespace: argocd
  syncPolicy:
    automated: {}
```

親の `root` は `apps` ディレクトリの Application を、`argocd` 名前空間に同期する。

```console
$ git -C config add api apps
$ git -C config commit -m "Add the api app and the apps directory"
[main c00d336] Add the api app and the apps directory
 2 files changed, 35 insertions(+)
 create mode 100644 api/deployment.yaml
 create mode 100644 apps/api.yaml
$ git -C config push
remote: . Processing 1 references
remote: Processed 1 references in total
To http://192.168.100.30:3000/alice/config.git
   5eed902..c00d336  main -> main
$ kubectl apply -f root-app.yaml
application.argoproj.io/root created
$ argocd app list -o name
argocd/api
argocd/podinfo
argocd/root
argocd/shop
```

`root` を一つ作っただけで、`api` の Application が自動で作られた。以後は `apps` に Application のマニフェストを足してコミットするだけで、Application が増える。

## ApplicationSet: Application をテンプレートから作る

似た Application を、環境ごと、クラスターごとに、たくさん作るなら、ApplicationSet を使う。ApplicationSet は、ジェネレーターが生み出す値の一覧と、Application のテンプレートから、Application を作る。次は `list` のジェネレーターで、環境の名前を並べて、同じ `api` ディレクトリを、環境ごとの名前空間（`web-dev` と `web-staging`）に、2 つ入れる。

ApplicationSet は `appset.yaml` に書く。

```yaml
apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata:
  name: web
  namespace: argocd
spec:
  generators:
    - list:
        elements:
          - env: dev
          - env: staging
  template:
    metadata:
      name: "web-{{env}}"
    spec:
      project: default
      source:
        repoURL: http://192.168.100.30:3000/alice/config.git
        targetRevision: main
        path: api
      destination:
        server: https://kubernetes.default.svc
        namespace: "web-{{env}}"
      syncPolicy:
        automated: {}
        syncOptions:
          - CreateNamespace=true
```

```console
$ kubectl apply -f appset.yaml
applicationset.argoproj.io/web created
$ kubectl get applicationset --namespace argocd
NAME   AGE
web    2s
$ argocd app list -o name
argocd/api
argocd/podinfo
argocd/root
argocd/shop
argocd/web-dev
argocd/web-staging
```

`{{env}}` の部分に、`elements` の値が入って、`web-dev` と `web-staging` の 2 つの Application ができた。`elements` に値を足せば、Application が増える。`list` のほかに、Git のディレクトリの一覧から作るジェネレーターや、登録されたクラスターごとに作るジェネレーターがある。

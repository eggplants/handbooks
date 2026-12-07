# Helm, Kustomize, App of Apps, and ApplicationSet

So far, you have put ready-to-use manifests in the Git repository. In practice, you often want to sync manifests written as Helm charts, or as Kustomize bases and overlays. Argo CD inspects the contents of a directory and renders Helm and Kustomize automatically. When Applications multiply, App of Apps and ApplicationSet let you generate them in bulk.

## Syncing a Helm chart

You can install a Helm chart directly from a chart repository (HTTP or OCI). In `source`, write the chart repository, `chart`, and `targetRevision` (the chart's version). Write the values in `helm.valuesObject`.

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

If you put a chart directory in a Git repository, point to that directory with `path`. If it has a `Chart.yaml`, it is rendered as a Helm chart. You can also point to a values file in the repository with `helm.valueFiles`.

Argo CD renders the chart with `helm template` and applies the resulting manifests. It does not use `helm install`, so no Helm release is created.

```console
$ helm list --namespace podinfo
NAME	NAMESPACE	REVISION	UPDATED	STATUS	CHART	APP VERSION
```

`helm list` shows nothing. You cannot operate this Application with `helm upgrade` or `helm rollback`. The GitOps way is to write changes in the Application's `helm.valuesObject` and manage that manifest in Git. `argocd app set` is a way to experiment, and its result differs from the manifest in Git.

```console
$ argocd app set podinfo --helm-set replicaCount=3
$ kubectl get deployment podinfo --namespace podinfo
NAME      READY   UP-TO-DATE   AVAILABLE   AGE
podinfo   3/3     3            3           15s
```

## Syncing Kustomize

If the directory that `path` points to has a `kustomization.yaml`, Argo CD renders it with Kustomize. You can use the same base and overlay layout as `kubectl apply -k`. Put a base and a production overlay in the repository.

```console
$ git clone http://192.168.100.30:3000/alice/config.git
Cloning into 'config'...
warning: You appear to have cloned an empty repository.
$ mkdir -p config/kustomize/base config/kustomize/overlays/prod
```

Write the following three files in the repository as `kustomize/base/deployment.yaml`, `kustomize/base/kustomization.yaml`, and `kustomize/overlays/prod/kustomization.yaml`.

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

Write the Application in `shop-app.yaml` outside the repository.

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

`sourceType` is `Kustomize`, and the overlay's contents (`replicas` of 2 and the image `nginx:1.29`) were applied.

## App of Apps: create Applications with an Application

As Applications multiply, running `kubectl apply` for each one becomes a chore. A setup in which you put the Application manifests in Git too and create one Application that syncs them is called App of Apps. The parent Application creates the child Applications as resources.

Put the child Application manifests in the repository's `apps` directory.

```console
$ mkdir -p config/apps config/api
```

Write the repository's `api/deployment.yaml`, the child Application's `apps/api.yaml`, and the parent's `root-app.yaml` (outside the repository) as follows.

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

The parent `root` syncs the Applications in the `apps` directory into the `argocd` namespace.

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

Just by creating `root`, you got the `api` Application created automatically. From now on, you add Applications just by adding Application manifests to `apps` and committing.

## ApplicationSet: create Applications from a template

When you create many similar Applications, one per environment or cluster, use an ApplicationSet. An ApplicationSet creates Applications from a list of values that generators produce and a template for the Application. The following uses the `list` generator to list environment names, and installs the same `api` directory twice, into a namespace for each environment (`web-dev` and `web-staging`).

Write the ApplicationSet in `appset.yaml`.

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

The `elements` values went into the `{{env}}` part, and two Applications, `web-dev` and `web-staging`, were created. If you add values to `elements`, more Applications appear. Besides `list`, there are generators that create Applications from a list of Git directories, and generators that create one per registered cluster.

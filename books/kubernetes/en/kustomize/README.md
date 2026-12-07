# Kustomize: bases and overlays

You want to use almost the same Deployment for development and production. What differs is only the namespace, the number of Pods, and the image tag. If you copy the manifest for each environment, then when you fix a shared part, you have to fix every copy. You could turn the manifest into a template and fill in values, but then the original manifest can no longer be read as it is.

Kustomize leaves the original manifest (the base) alone, writes only the differences for each environment (the overlays) separately, and layers them to produce the finished manifest. There is no template syntax, and the base stays an ordinary manifest that you can apply as it is with `kubectl apply -k base`. Kustomize is built into `kubectl` (see `Kustomize Version` in `kubectl version --client` for its version).

![Layer an overlay's differences onto the base to produce the finished manifest](../images/kustomize-flow.svg)

## Writing the base

Put the manifests and a `kustomization.yaml` in the base directory. `kustomization.yaml` lists the resources that the base includes. `configMapGenerator` creates a ConfigMap from literals or files.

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

`kubectl kustomize` reads the directory's `kustomization.yaml` and prints the finished manifest to standard output. It does nothing to the cluster.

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

A hash computed from the contents was added to the end of the `ConfigMap` name. The name in the Deployment's `configMapRef` was also rewritten to the hashed name. When you change the contents of the ConfigMap, the name changes, so the Deployment's `template` changes too, and the Pods are replaced. This mechanism solves the problem you saw in [ConfigMap: keep configuration outside the Pod](../config/configmap.md), where changing a ConfigMap does not update environment variables.

## Layering differences with overlays

The differences for development are the namespace and the value of `LOG_LEVEL`. Write the path to the base in `resources` to layer on top of it. The namespace manifest is created with the same `kustomization.yaml`.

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

The differences for production are, in addition to the namespace, a name prefix, labels, the image tag, the number of Pods, and an added `requests`. For fine-grained rewrites such as `requests`, write just the parts you want to change in a patch file.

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

| Key | Content |
|---|---|
| `namespace` | Sets the namespace of the resources that belong to a namespace |
| `namePrefix` / `nameSuffix` | Adds a prefix or suffix to the names of resources other than `Namespace`. Names that refer to them are rewritten too |
| `labels` | Adds labels to all resources |
| `images` | Rewrites image names and tags. `name` is the original image name |
| `replicas` | Rewrites `replicas` of Deployments and similar resources |
| `patches` | Layers on patches. You write just the parts to change in a file |
| `configMapGenerator` / `secretGenerator` | Creates ConfigMaps and Secrets. `behavior: merge` layers values onto the base's ConfigMap, and for the same key the overlay's value takes priority |

Pass the overlay to `kubectl kustomize` to check the finished result.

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

`prod-` was added to the names, `replicas` is 3, the image tag is 1.29, and `requests` were added. `LOG_LEVEL` in the ConfigMap is still the base's `info`.

## `kubectl apply -k`: apply the result

`kubectl apply -k DIRECTORY` applies the finished manifest as it is. `kubectl diff -k` shows the difference before you apply.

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

Separate Deployments created from the base now exist in the `dev` and `prod` namespaces. `LOG_LEVEL` in the ConfigMap in `dev` is `debug`, which the overlay layered on.

## Changing a ConfigMap's contents replaces the Pods

Change `LOG_LEVEL` in `dev` and apply again.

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

A ConfigMap with a new hash was created, and the Deployment was updated. The old ConfigMap remains. `kubectl apply -k` does not delete resources that are no longer used. Delete what you no longer need separately.

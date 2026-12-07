# `automated` / `prune` / `selfHeal`: sync automatically

Having a person run `argocd app sync` every time you commit to Git does not fit the purpose of GitOps. You want Argo CD to apply the change to the cluster once you commit. You configure automatic sync in the Application's `syncPolicy`.

The examples in this section use the same `web` directory as the previous section while changing the sync settings. Unlike the previous section, there is no Service, only the Deployment. First, set up this state.

```console
$ git clone http://192.168.100.30:3000/alice/config.git
Cloning into 'config'...
warning: You appear to have cloned an empty repository.
$ mkdir config/web
```

In the repository, write the following Deployment in `web/deployment.yaml`.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 2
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
```

Write the Application manifest in `application.yaml` outside the repository.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: web
  namespace: argocd
spec:
  project: default
  source:
    repoURL: http://192.168.100.30:3000/alice/config.git
    targetRevision: main
    path: web
  destination:
    server: https://kubernetes.default.svc
    namespace: web
  syncPolicy:
    syncOptions:
      - CreateNamespace=true
```

Commit and push the Deployment, create the Application, and run the first sync.

```console
$ git -C config add web
$ git -C config commit -m "Add web"
[main (root-commit) beb711f] Add web
 1 file changed, 17 insertions(+)
 create mode 100644 web/deployment.yaml
$ git -C config push -u origin main
remote: . Processing 1 references
remote: Processed 1 references in total
To http://192.168.100.30:3000/alice/config.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
$ kubectl apply -f application.yaml
application.argoproj.io/web created
$ argocd app sync web | tail -n 3
GROUP  KIND        NAMESPACE  NAME  STATUS   HEALTH       HOOK  MESSAGE
       Namespace              web   Running  Synced             namespace/web created
apps   Deployment  web        web   Synced   Progressing        deployment.apps/web created
$ argocd app get web | grep -E 'Sync Policy|Sync Status'
Sync Policy:        Manual
Sync Status:        Synced to main (beb711f)
```

`Sync Policy` is `Manual`. In this state, even if you change Git, the cluster does not change until a person syncs.

## `automated`: apply Git changes automatically

If you write `syncPolicy.automated`, Argo CD syncs automatically when it finds a difference between Git and the cluster. You can also set it with `argocd app set`.

```console
$ argocd app set web --sync-policy automated
$ argocd app get web | grep -E 'Sync Policy'
Sync Policy:        Automated
```

In a manifest, add `automated: {}` to `syncPolicy`.

```yaml
spec:
  syncPolicy:
    automated: {}
```

Change `replicas` to 3 and push. By default, Argo CD checks the Git repository at an interval of two to three minutes. This interval is `timeout.reconciliation` in `argocd-cm` (120 seconds) plus a jitter of up to 60 seconds. To make it check without waiting, add `--refresh` to make it reread the Application.

```console
$ sed -i 's/replicas: 2/replicas: 3/' config/web/deployment.yaml
$ git -C config commit -am "Scale web to 3"
[main de0efa5] Scale web to 3
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git -C config push
remote: . Processing 1 references
remote: Processed 1 references in total
To http://192.168.100.30:3000/alice/config.git
   beb711f..de0efa5  main -> main
$ argocd app get web --refresh > /dev/null
$ kubectl get deployment web --namespace web
NAME   READY   UP-TO-DATE   AVAILABLE   AGE
web    3/3     3            3           2s
$ argocd app get web | grep -E 'Sync Status'
Sync Status:        Synced to main (de0efa5)
$ argocd app history web
SOURCE  http://192.168.100.30:3000/alice/config.git
ID      DATE                           REVISION
0       2026-12-07 10:47:25 +0900 JST  main (beb711f)
1       2026-12-07 10:47:26 +0900 JST  main (de0efa5)
```

No one synced anything, but the Deployment's `replicas` became 3, and `Sync Status` went back to `Synced`. The row with `ID` 1 in `argocd app history` is the sync that happened automatically (the row with `ID` 0 is the first sync that a person ran).

## `prune`: delete from the cluster what you deleted from Git

By default, automatic sync only creates and updates what is written in Git, and it does not delete from the cluster what has been removed from Git. This is a safe default that prevents resources from being deleted by mistake. To check, add a ConfigMap and then delete it.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: web-config
data:
  mode: demo
```

```console
$ git -C config add web/configmap.yaml
$ git -C config commit -m "Add web-config"
[main d4d0676] Add web-config
 1 file changed, 6 insertions(+)
 create mode 100644 web/configmap.yaml
$ git -C config push
remote: . Processing 1 references
remote: Processed 1 references in total
To http://192.168.100.30:3000/alice/config.git
   de0efa5..d4d0676  main -> main
$ argocd app get web --refresh > /dev/null
$ kubectl get configmap web-config --namespace web
NAME         DATA   AGE
web-config   1      1s
$ git -C config rm web/configmap.yaml
rm 'web/configmap.yaml'
$ git -C config commit -m "Remove web-config"
[main bce76d8] Remove web-config
 1 file changed, 6 deletions(-)
 delete mode 100644 web/configmap.yaml
$ git -C config push
remote: . Processing 1 references
remote: Processed 1 references in total
To http://192.168.100.30:3000/alice/config.git
   d4d0676..bce76d8  main -> main
$ argocd app get web --refresh
Name:               argocd/web
Project:            default
Server:             https://kubernetes.default.svc
Namespace:          web
URL:                https://localhost:8085/applications/web
Source:
- Repo:             http://192.168.100.30:3000/alice/config.git
  Target:           main
  Path:             web
SyncWindow:         Sync Allowed
Sync Policy:        Automated
Sync Status:        OutOfSync from main (bce76d8)
Health Status:      Healthy

GROUP  KIND        NAMESPACE  NAME        STATUS     HEALTH   HOOK  MESSAGE
       ConfigMap   web        web-config  OutOfSync                 configmap/web-config created
apps   Deployment  web        web         Synced     Healthy        deployment.apps/web unchanged
$ kubectl get configmap web-config --namespace web
NAME         DATA   AGE
web-config   1      1s
```

The ConfigMap is gone from Git but remains in the cluster. The Application shows `OutOfSync`, because a resource that is not in Git remains. When you enable `prune`, it is deleted.

```console
$ argocd app set web --sync-policy automated --auto-prune
$ argocd app get web --refresh > /dev/null
$ kubectl get configmap web-config --namespace web
Error from server (NotFound): configmaps "web-config" not found
```

## `selfHeal`: undo direct changes to the cluster

Automatic sync runs when Git changes. It does not run when a cluster resource is changed directly while Git stays the same. Try setting `replicas` to 5 with `kubectl scale`.

```console
$ kubectl scale deployment web --replicas=5 --namespace web
deployment.apps/web scaled
$ argocd app get web --refresh | grep -E 'Sync Status'
Sync Status:        OutOfSync from main (bce76d8)
$ kubectl get deployment web --namespace web
NAME   READY   UP-TO-DATE   AVAILABLE   AGE
web    3/5     5            3           4s
```

Git still says 3, but the cluster is at 5, and the Application only reports `OutOfSync`. If you enable `selfHeal`, Argo CD reverts the direct change to the contents of Git.

```console
$ argocd app set web --sync-policy automated --auto-prune --self-heal
$ argocd app get web --refresh > /dev/null
$ kubectl get deployment web --namespace web
NAME   READY   UP-TO-DATE   AVAILABLE   AGE
web    3/3     3            3           4s
$ argocd app get web | grep -E 'Sync Status'
Sync Status:        Synced to main (bce76d8)
```

The direct change was reverted to the contents of Git. While `selfHeal` is enabled, even if you change a field written in the manifest with `kubectl`, it is reverted to Git's value. When you want to change something temporarily, without writing it to Git, for an urgent investigation, stop automatic sync first (`argocd app set web --sync-policy none`).

You write the settings so far in a manifest like this.

```yaml
spec:
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
```

## `syncOptions`: detailed sync settings

If you write them in `syncOptions`, you can change in detail how the sync is performed.

| Option | Content |
|---|---|
| `CreateNamespace=true` | Create the destination namespace if it does not exist |
| `ServerSideApply=true` | Apply with server-side apply. You use it for large manifests, or when you share fields with another controller |
| `PruneLast=true` | Defer deleting unneeded resources until after the other syncs finish |
| `ApplyOutOfSyncOnly=true` | Apply only the resources that differ |

## Sync order

By default, a sync applies resources in a fixed order by resource kind. When you want to change the order, add the annotation `argocd.argoproj.io/sync-wave` to the resources. The value is an integer, and the smaller one is applied first. If you add nothing, it is 0, and negative values are allowed. For example, you use it when you want a database migration Job to run before the application.

```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-wave: "-1"
```

To run something before or after a sync, add a hook annotation (`argocd.argoproj.io/hook: PreSync` or `PostSync`) to a resource such as a Job, and it runs at that point in the sync.

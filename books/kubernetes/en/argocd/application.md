# Application: sync manifests from Git

An Application is what tells Argo CD which manifests, in which directory of which repository, to install where. An Application is one kind of Kubernetes resource that you create in the `argocd` namespace.

## Putting manifests in Git

First, put the application's manifests in the Git repository. Clone an empty repository, write an nginx Deployment in a `web` directory, and push it.

```console
$ git clone http://192.168.100.30:3000/alice/config.git
Cloning into 'config'...
warning: You appear to have cloned an empty repository.
$ mkdir config/web
```

Write the following two files in the repository as `web/deployment.yaml` and `web/service.yaml`.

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

After you save them, commit. `git -C config` runs the Git command as if you had moved into the `config` directory.

```console
$ git -C config add web
$ git -C config commit -m "Add web"
[main (root-commit) 350c725] Add web
 2 files changed, 26 insertions(+)
 create mode 100644 web/deployment.yaml
 create mode 100644 web/service.yaml
$ git -C config push -u origin main
remote: . Processing 1 references
remote: Processed 1 references in total
To http://192.168.100.30:3000/alice/config.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

## Creating an Application

The following Application installs the repository's `web` directory into the `web` namespace of the same cluster.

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

| Key | Meaning |
|---|---|
| `spec.project` | The Project that the Application belongs to |
| `spec.source.repoURL` | The Git repository that holds the manifests |
| `spec.source.targetRevision` | A branch, tag, or commit. For a branch, Argo CD follows its head |
| `spec.source.path` | The directory in the repository that holds the manifests |
| `spec.destination.server` | The API server of the cluster to install into. The cluster where Argo CD itself runs is `https://kubernetes.default.svc` |
| `spec.destination.namespace` | The namespace to install into |
| `spec.syncPolicy.syncOptions` | Detailed settings for syncing. `CreateNamespace=true` creates the namespace if it does not exist |

```console
$ kubectl apply -f application.yaml
application.argoproj.io/web created
$ argocd app list
NAME        CLUSTER                         NAMESPACE  PROJECT  STATUS     HEALTH   SYNCPOLICY  CONDITIONS  REPO                                         PATH  TARGET
argocd/web  https://kubernetes.default.svc  web        default  OutOfSync  Missing  Manual      <none>      http://192.168.100.30:3000/alice/config.git  web   main
```

You can also create the same thing with `argocd app create`. Writing it in a manifest has the advantage that you can keep the Application itself in a Git repository and manage it there.

```console
$ argocd app create web --repo http://192.168.100.30:3000/alice/config.git --revision main --path web \
    --dest-server https://kubernetes.default.svc --dest-namespace web --sync-option CreateNamespace=true
```

The Application you created is `OutOfSync` (Git and the cluster differ) and `Missing` (the resources do not exist yet). That is natural, since nothing has been installed yet. You see the detailed state with `argocd app get`.

```console
$ argocd app get web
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
Sync Policy:        Manual
Sync Status:        OutOfSync from main (350c725)
Health Status:      Missing

GROUP  KIND        NAMESPACE  NAME  STATUS     HEALTH   HOOK  MESSAGE
       Service     web        web   OutOfSync  Missing
apps   Deployment  web        web   OutOfSync  Missing
```

## `argocd app sync`: apply to the cluster

A sync is the operation that applies the manifests in Git to the cluster.

```console
$ argocd app sync web
TIMESTAMP                  GROUP        KIND   NAMESPACE                  NAME    STATUS    HEALTH        HOOK  MESSAGE
2026-12-07T10:45:02+09:00            Service         web                   web  OutOfSync  Missing
2026-12-07T10:45:02+09:00   apps  Deployment         web                   web  OutOfSync  Missing
2026-12-07T10:45:02+09:00          Namespace                               web   Running   Synced              namespace/web created
2026-12-07T10:45:02+09:00            Service         web                   web  OutOfSync  Missing              service/web created
2026-12-07T10:45:02+09:00   apps  Deployment         web                   web  OutOfSync  Missing              deployment.apps/web created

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
Sync Policy:        Manual
Sync Status:        Synced to main (350c725)
Health Status:      Progressing

Operation:          Sync
Sync Revision:      350c72585b0b6ce647f9f52ca852fc6681626dfc
Phase:              Succeeded
Start:              2026-12-07 10:45:02 +0900 JST
Finished:           2026-12-07 10:45:02 +0900 JST
Duration:           0s
Message:            successfully synced (all tasks run)

GROUP  KIND        NAMESPACE  NAME  STATUS   HEALTH       HOOK  MESSAGE
       Namespace              web   Running  Synced             namespace/web created
       Service     web        web   Synced   Healthy            service/web created
apps   Deployment  web        web   Synced   Progressing        deployment.apps/web created
$ argocd app get web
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
Sync Policy:        Manual
Sync Status:        Synced to main (350c725)
Health Status:      Healthy

GROUP  KIND        NAMESPACE  NAME  STATUS   HEALTH   HOOK  MESSAGE
       Namespace              web   Running  Synced         namespace/web created
       Service     web        web   Synced   Healthy        service/web created
apps   Deployment  web        web   Synced   Healthy        deployment.apps/web created
$ kubectl get all --namespace web
NAME                       READY   STATUS    RESTARTS   AGE
pod/web-689b9bdbdd-gn8qd   1/1     Running   0          6s
pod/web-689b9bdbdd-tfb42   1/1     Running   0          6s

NAME          TYPE        CLUSTER-IP      EXTERNAL-IP   PORT(S)   AGE
service/web   ClusterIP   10.43.131.101   <none>        80/TCP    6s

NAME                  READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/web   2/2     2            2           6s

NAME                             DESIRED   CURRENT   READY   AGE
replicaset.apps/web-689b9bdbdd   2         2         2       6s
```

The table that `argocd app sync` prints at the end shows the state right after the sync operation finished, so `OutOfSync` and `Missing` remain in it. If you then look with `argocd app get`, `Sync Status` is `Synced`, and `Health Status` is `Progressing` until the Deployment's Pods are ready and `Healthy` once they are. A Deployment and a Service have been created in the `web` namespace.

## Changing Git and syncing

Change `replicas` to 3, commit, and push. By default, Argo CD checks Git at an interval of two to three minutes. To make it check without waiting, run `argocd app get` with `--refresh`.

```console
$ sed -i 's/replicas: 2/replicas: 3/' config/web/deployment.yaml
$ git -C config commit -am "Scale web to 3"
[main d21dbf1] Scale web to 3
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git -C config push
remote: . Processing 1 references
remote: Processed 1 references in total
To http://192.168.100.30:3000/alice/config.git
   350c725..d21dbf1  main -> main
$ argocd app get web --refresh | grep -E 'Sync Status|Health Status'
Sync Status:        OutOfSync from main (d21dbf1)
Health Status:      Healthy
```

`Sync Status` became `OutOfSync`. You can see the difference with `argocd app diff`.

```console
$ argocd app diff web

===== apps/Deployment web/web ======
94c94
<   replicas: 2
---
>   replicas: 3
```

`<` is the cluster's current state, and `>` is the contents of Git. When there is a difference, `argocd app diff` exits with status 1 (0 if there is none). After you check the difference, sync.

```console
$ argocd app sync web | tail -n 4

GROUP  KIND        NAMESPACE  NAME  STATUS     HEALTH   HOOK  MESSAGE
       Service     web        web   Synced     Healthy        service/web unchanged
apps   Deployment  web        web   OutOfSync  Healthy        deployment.apps/web configured
$ kubectl get deployment web --namespace web
NAME   READY   UP-TO-DATE   AVAILABLE   AGE
web    3/3     3            3           7s
$ argocd app history web
SOURCE  http://192.168.100.30:3000/alice/config.git
ID      DATE                           REVISION
0       2026-12-07 10:45:02 +0900 JST  main (350c725)
1       2026-12-07 10:45:09 +0900 JST  main (d21dbf1)
```

`argocd app history` records which commit was applied at each sync.

## Deleting an Application

`argocd app delete` deletes an Application. It also deletes the resources that the Application installed. To delete only the Application and keep the resources, add `--cascade=false`. When you delete an Application with `kubectl delete`, the resources are deleted too if the Application has the finalizer `resources-finalizer.argocd.argoproj.io`, and only the Application is deleted if it does not.

```console
$ argocd app delete web --yes
application 'web' deleted
$ kubectl get deployments --namespace web
No resources found in web namespace.
$ kubectl get namespace web
NAME   STATUS   AGE
web    Active   9s
```

The `web` namespace created with `CreateNamespace=true` is not managed as one of the Application's resources, so it remains even when you delete the Application.

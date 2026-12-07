# Applying Git changes with Argo CD

You want to put all of an application's configuration in a Git repository and apply changes just by committing. When something goes wrong, you want to be able to undo the commit and go back. You set up Argo CD's automatic sync (`automated`, `prune`, `selfHeal`) and try this flow from start to finish.

## Preparing

Put an nginx Deployment in the repository and create an Application. Enable `automated`, `prune`, and `selfHeal` on the Application.

```console
$ git clone http://192.168.100.30:3000/alice/config.git
Cloning into 'config'...
warning: You appear to have cloned an empty repository.
$ mkdir config/web
```

Write the following in the repository's `web/deployment.yaml` and in `application.yaml` outside the repository.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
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
        - name: nginx
          image: nginx:1.28
```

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
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
```

```console
$ git -C config add web
$ git -C config commit -m "Add web with nginx 1.28"
[main (root-commit) a35b28a] Add web with nginx 1.28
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
$ argocd app get web | grep -E 'Sync Policy|Sync Status|Health Status'
Sync Policy:        Automated (Prune)
Sync Status:        Synced to main (a35b28a)
Health Status:      Healthy
```

The first commit was synced automatically, and the Application became `Healthy`.

## Applying a change by committing

Upgrade the nginx version. All you do is rewrite the manifest, commit, and push.

```console
$ sed -i 's/nginx:1.28/nginx:1.29/' config/web/deployment.yaml
$ git -C config commit -am "Update nginx to 1.29"
[main d54afa7] Update nginx to 1.29
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git -C config push
remote: . Processing 1 references
remote: Processed 1 references in total
To http://192.168.100.30:3000/alice/config.git
   a35b28a..d54afa7  main -> main
$ argocd app get web --refresh > /dev/null
$ kubectl get deployment web --namespace web -o wide
NAME   READY   UP-TO-DATE   AVAILABLE   AGE   CONTAINERS   IMAGES       SELECTOR
web    3/3     3            3           3s    nginx        nginx:1.29   app=web
```

You did not use `kubectl`, yet the image was updated to `nginx:1.29`. So that you do not have to wait for the interval at which Argo CD checks Git (two to three minutes), `argocd app get web --refresh` is run after the commit to make it reread.

## Undoing a failed change by reverting the commit

Push a commit that writes a tag that does not exist.

```console
$ sed -i 's/nginx:1.29/nginx:no-such-tag/' config/web/deployment.yaml
$ git -C config commit -am "Update nginx to a new tag"
[main 966435f] Update nginx to a new tag
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git -C config push
remote: . Processing 1 references
remote: Processed 1 references in total
To http://192.168.100.30:3000/alice/config.git
   d54afa7..966435f  main -> main
$ argocd app get web --refresh > /dev/null
$ argocd app get web | grep -E 'Sync Status|Health Status'
Sync Status:        Synced to main (966435f)
Health Status:      Progressing
$ kubectl get pods --namespace web
NAME                   READY   STATUS             RESTARTS   AGE
web-689b9bdbdd-55vfq   1/1     Running            0          21s
web-689b9bdbdd-5qvll   1/1     Running            0          21s
web-689b9bdbdd-kxmxc   1/1     Running            0          22s
web-bd94b4874-s5plb    0/1     ImagePullBackOff   0          20s
```

The Application is `Synced`, because it was applied as written in Git, but its `Health Status` is `Progressing`. The new Pod cannot pull its image (`ImagePullBackOff`), and the Deployment's update does not complete. The old Pods are not replaced and keep running, so the service does not stop ([`kubectl rollout`: rolling updates and rollbacks](../workloads/rollout.md)).

To fix it, revert that commit in Git. `git revert` creates a new commit that undoes the changes of the specified commit, and it does not rewrite history.

```console
$ git -C config revert --no-edit HEAD
[main 07bb9e9] Revert "Update nginx to a new tag"
 Date: Mon Dec 7 11:11:24 2026 +0900
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git -C config push
remote: . Processing 1 references
remote: Processed 1 references in total
To http://192.168.100.30:3000/alice/config.git
   966435f..07bb9e9  main -> main
$ argocd app get web --refresh > /dev/null
$ argocd app get web | grep -E 'Sync Status|Health Status'
Sync Status:        Synced to main (07bb9e9)
Health Status:      Healthy
$ kubectl get deployment web --namespace web -o wide
NAME   READY   UP-TO-DATE   AVAILABLE   AGE   CONTAINERS   IMAGES       SELECTOR
web    3/3     3            3           24s   nginx        nginx:1.29   app=web
```

The Git history keeps both the failed commit and the commit that reverted it.

```console
$ git -C config log --oneline
07bb9e9 Revert "Update nginx to a new tag"
966435f Update nginx to a new tag
d54afa7 Update nginx to 1.29
a35b28a Add web with nginx 1.28
```

## Reverting direct changes to the cluster

`selfHeal` is enabled, so even if you change a cluster resource directly, it returns to the contents of Git.

```console
$ kubectl scale deployment web --replicas=1 --namespace web
deployment.apps/web scaled
$ argocd app get web --refresh > /dev/null
$ kubectl get deployment web --namespace web
NAME   READY   UP-TO-DATE   AVAILABLE   AGE
web    3/3     3            3           26s
```

Even after you set `replicas` to 1, it returned to Git's 3. While `selfHeal` is enabled, direct changes to the fields written in the manifest are reverted to Git's values. But, as in the previous section, while there is a change that does not finish applying, Git and the cluster stay out of step.

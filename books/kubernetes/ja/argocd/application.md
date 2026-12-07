# Application: Git のマニフェストを同期する

Argo CD に、どのリポジトリの、どのディレクトリのマニフェストを、どこに入れるのかを教えるのが、Application である。Application は `argocd` 名前空間に作る、Kubernetes のリソースの一つである。

## Git にマニフェストを置く

まず、Git のリポジトリに、アプリケーションのマニフェストを置く。空のリポジトリをクローンして、`web` ディレクトリに、nginx の Deployment を書いて、プッシュする。

```console
$ git clone http://192.168.100.30:3000/alice/config.git
Cloning into 'config'...
warning: You appear to have cloned an empty repository.
$ mkdir config/web
```

リポジトリの `web/deployment.yaml` と `web/service.yaml` には次の 2 つを書く。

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

保存したら、コミットする。`git -C config` は、`config` ディレクトリに移ったものとして、Git のコマンドを実行する。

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

## Application を作る

次の Application はリポジトリの `web` ディレクトリを、同じクラスターの `web` 名前空間に入れる。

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

| キー | 意味 |
|---|---|
| `spec.project` | Application が属する Project |
| `spec.source.repoURL` | マニフェストのある Git のリポジトリ |
| `spec.source.targetRevision` | ブランチ、タグ、コミット。ブランチなら、その先頭を追う |
| `spec.source.path` | リポジトリの中の、マニフェストのあるディレクトリ |
| `spec.destination.server` | 入れ先のクラスターの API サーバー。Argo CD が動いているクラスター自身は `https://kubernetes.default.svc` |
| `spec.destination.namespace` | 入れ先の名前空間 |
| `spec.syncPolicy.syncOptions` | 同期の細かい指定。`CreateNamespace=true` は、名前空間がなければ作る |

```console
$ kubectl apply -f application.yaml
application.argoproj.io/web created
$ argocd app list
NAME        CLUSTER                         NAMESPACE  PROJECT  STATUS     HEALTH   SYNCPOLICY  CONDITIONS  REPO                                         PATH  TARGET
argocd/web  https://kubernetes.default.svc  web        default  OutOfSync  Missing  Manual      <none>      http://192.168.100.30:3000/alice/config.git  web   main
```

`argocd app create` で、同じものを作る方法もある。マニフェストに書く方法には、Application そのものを Git のリポジトリに置いて管理できる利点がある。

```console
$ argocd app create web --repo http://192.168.100.30:3000/alice/config.git --revision main --path web \
    --dest-server https://kubernetes.default.svc --dest-namespace web --sync-option CreateNamespace=true
```

作った Application は `OutOfSync`（Git とクラスターが違う）で、`Missing`（リソースがまだない）である。まだ何も入れていないので、当然である。詳しい状態は `argocd app get` で見る。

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

## `argocd app sync`: クラスターに反映する

同期は Git のマニフェストを、クラスターに反映する操作である。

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

`argocd app sync` が最後に出す表は、同期の操作が終わった直後の状態なので、`OutOfSync` や `Missing` が残っている。続けて `argocd app get` で見ると、`Sync Status` は `Synced` になっていて、`Health Status` は Deployment の Pod が準備できるまで `Progressing`、準備できると `Healthy` になる。Deployment と Service が、`web` 名前空間に作られている。

## Git を変えて、同期する

`replicas` を 3 に変えて、コミットして、プッシュする。Argo CD は既定で 2 分から 3 分の間隔で Git を確かめる。待たずに確かめさせるには、`--refresh` を付けて、`argocd app get` を実行する。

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

`Sync Status` が `OutOfSync` になった。差分は `argocd app diff` で見られる。

```console
$ argocd app diff web

===== apps/Deployment web/web ======
94c94
<   replicas: 2
---
>   replicas: 3
```

`<` がクラスターの今の状態、`>` が Git の内容である。差分があるとき、`argocd app diff` は終了ステータス 1 で終わる（差がなければ 0）。差を確かめたら、同期する。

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

`argocd app history` は、同期のたびに、どのコミットを反映したかを記録する。

## Application を消す

`argocd app delete` は、Application を消す。Application が入れたリソースも、あわせて消す。リソースを残して Application だけを消すには、`--cascade=false` を付ける。`kubectl delete` で Application を消すときは、Application に `resources-finalizer.argocd.argoproj.io` の finalizer が付いていれば、リソースも消え、付いていなければ、Application だけが消える。

```console
$ argocd app delete web --yes
application 'web' deleted
$ kubectl get deployments --namespace web
No resources found in web namespace.
$ kubectl get namespace web
NAME   STATUS   AGE
web    Active   9s
```

`CreateNamespace=true` で作った名前空間 `web` は Application のリソースとして管理されないので、Application を消しても、残る。

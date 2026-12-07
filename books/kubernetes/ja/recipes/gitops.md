# Git の変更を Argo CD で反映する

アプリケーションの設定を、すべて Git のリポジトリに置いて、変更はコミットだけで反映したい。うまくいかなかったときは、コミットを取り消して、元に戻せるようにしたい。Argo CD の自動の同期（`automated`、`prune`、`selfHeal`）を設定して、この流れを通して試す。

## 準備する

リポジトリに、nginx の Deployment を置いて、Application を作る。Application は `automated`、`prune`、`selfHeal` を有効にする。

```console
$ git clone http://192.168.100.30:3000/alice/config.git
Cloning into 'config'...
warning: You appear to have cloned an empty repository.
$ mkdir config/web
```

リポジトリの `web/deployment.yaml` と、リポジトリの外の `application.yaml` には、次を書く。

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

最初のコミットが自動で同期されて、`Healthy` になった。

## 変更を、コミットで反映する

nginx のバージョンを上げる。マニフェストを書き換えて、コミットしてプッシュするだけである。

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

`kubectl` は使っていないが、イメージが `nginx:1.29` に更新された。Argo CD が Git を確かめる間隔（2 分から 3 分）を待たないよう、コミットのあとで `argocd app get web --refresh` を実行して、読み直させている。

## 失敗した変更を、コミットを取り消して戻す

存在しないタグを書いたコミットを、プッシュする。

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

Application は `Synced` で、Git のとおりに反映されたが、`Health Status` は `Progressing` である。新しい Pod はイメージを取得できず（`ImagePullBackOff`）、Deployment の更新は完了しない。古い Pod は入れ替えられずに動き続けるので、サービスは止まらない（[「`kubectl rollout`: ローリングアップデートとロールバック」](../workloads/rollout.md)）。

直すには、Git でそのコミットを取り消す。`git revert` は、指定したコミットの変更を打ち消す新しいコミットを作り、履歴は書き換えない。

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

Git の履歴には失敗したコミットと、それを取り消したコミットが、両方残る。

```console
$ git -C config log --oneline
07bb9e9 Revert "Update nginx to a new tag"
966435f Update nginx to a new tag
d54afa7 Update nginx to 1.29
a35b28a Add web with nginx 1.28
```

## クラスターへの直接の変更を、元に戻す

`selfHeal` を有効にしているので、クラスターのリソースを、直接変えても、Git の内容に戻る。

```console
$ kubectl scale deployment web --replicas=1 --namespace web
deployment.apps/web scaled
$ argocd app get web --refresh > /dev/null
$ kubectl get deployment web --namespace web
NAME   READY   UP-TO-DATE   AVAILABLE   AGE
web    3/3     3            3           26s
```

`replicas` を 1 にしても、Git の 3 に戻った。`selfHeal` が有効なあいだ、マニフェストに書いたフィールドへの直接の変更は、Git の値に戻る。ただし、前の節のように、反映が進まない変更があるあいだは、Git とクラスターが食い違う。

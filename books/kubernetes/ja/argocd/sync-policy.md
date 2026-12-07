# `automated` / `prune` / `selfHeal`: 自動で同期する

Git にコミットするたびに、`argocd app sync` を人が実行するのは、GitOps の目的に合わない。コミットしたら、あとは Argo CD がクラスターに反映してほしい。自動の同期は Application の `syncPolicy` で設定する。

この節の例は前の節と同じ `web` ディレクトリを、同期の設定を変えながら使う。前の節と違って、Service は置かず、Deployment だけにする。最初に、この状態を作る。

```console
$ git clone http://192.168.100.30:3000/alice/config.git
Cloning into 'config'...
warning: You appear to have cloned an empty repository.
$ mkdir config/web
```

リポジトリの `web/deployment.yaml` には次の Deployment を書く。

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

Application のマニフェストは、リポジトリの外の `application.yaml` に書く。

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

Deployment をコミットしてプッシュし、Application を作って、最初の同期をする。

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

`Sync Policy` が `Manual` である。この状態では Git を変えても、人が同期するまで、クラスターは変わらない。

## `automated`: Git の変更を、自動で反映する

`syncPolicy.automated` を書くと、Argo CD が、Git とクラスターの差を見つけたときに、自動で同期する。`argocd app set` でも設定できる。

```console
$ argocd app set web --sync-policy automated
$ argocd app get web | grep -E 'Sync Policy'
Sync Policy:        Automated
```

マニフェストで書くなら、`syncPolicy` に `automated: {}` を足す。

```yaml
spec:
  syncPolicy:
    automated: {}
```

`replicas` を 3 に変えて、プッシュする。Argo CD は Git のリポジトリを、既定で 2 分から 3 分の間隔で確かめる。この間隔は `argocd-cm` の `timeout.reconciliation`（120 秒）に、最大 60 秒の揺らぎを足した値である。待たずに確かめさせるために、`--refresh` を付けて Application を読み直させる。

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

人は何も同期していないが、Deployment の `replicas` が 3 になり、`Sync Status` は `Synced` に戻った。`argocd app history` の `ID` が 1 の行が、自動で行われた同期である（`ID` が 0 の行は、人が実行した最初の同期）。

## `prune`: Git から消したものを、クラスターからも消す

自動の同期は、既定では Git に書かれたものを作ったり更新したりするだけで、Git から消えたものは、クラスターから消さない。誤ってリソースが消えるのを防ぐための、安全側の既定である。確かめるために、ConfigMap を追加して、消す。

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

ConfigMap は Git から消えたのに、クラスターに残っている。Application は、Git にないリソースが残っているとして、`OutOfSync` を表示する。`prune` を有効にすると、消える。

```console
$ argocd app set web --sync-policy automated --auto-prune
$ argocd app get web --refresh > /dev/null
$ kubectl get configmap web-config --namespace web
Error from server (NotFound): configmaps "web-config" not found
```

## `selfHeal`: クラスターへの直接の変更を、元に戻す

自動の同期は、Git が変わったときに動く。Git が変わらないまま、クラスターのリソースが、直接変えられたときは、動かない。`kubectl scale` で、`replicas` を 5 にしてみる。

```console
$ kubectl scale deployment web --replicas=5 --namespace web
deployment.apps/web scaled
$ argocd app get web --refresh | grep -E 'Sync Status'
Sync Status:        OutOfSync from main (bce76d8)
$ kubectl get deployment web --namespace web
NAME   READY   UP-TO-DATE   AVAILABLE   AGE
web    3/5     5            3           4s
```

Git は 3 のままだが、クラスターは 5 になっていて、Application は `OutOfSync` と知らせるだけである。`selfHeal` を有効にすると、Argo CD が、直接の変更を、Git の内容に戻す。

```console
$ argocd app set web --sync-policy automated --auto-prune --self-heal
$ argocd app get web --refresh > /dev/null
$ kubectl get deployment web --namespace web
NAME   READY   UP-TO-DATE   AVAILABLE   AGE
web    3/3     3            3           4s
$ argocd app get web | grep -E 'Sync Status'
Sync Status:        Synced to main (bce76d8)
```

直接の変更が Git の内容に戻った。`selfHeal` が有効なあいだはマニフェストに書いてあるフィールドを `kubectl` で変えても、Git の値に戻される。緊急の調査のために、Git に書かないまま一時的に変えたいときは、先に自動の同期を止める（`argocd app set web --sync-policy none`）。

これまでの設定はマニフェストでは次のように書く。

```yaml
spec:
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
```

## `syncOptions`: 同期の細かい指定

`syncOptions` に書くと、同期のやり方を、細かく変えられる。

| オプション | 内容 |
|---|---|
| `CreateNamespace=true` | 入れ先の名前空間がなければ作る |
| `ServerSideApply=true` | サーバーサイド適用で反映する。大きなマニフェストや、ほかのコントローラーとフィールドを分け合うときに使う |
| `PruneLast=true` | 不要なリソースを消すのを、ほかの同期が終わったあとに回す |
| `ApplyOutOfSyncOnly=true` | 差のあるリソースだけを反映する |

## 同期の順番

同期は既定ではリソースの種類ごとに決まった順番で行われる。順番を変えたいときは、リソースに `argocd.argoproj.io/sync-wave` のアノテーションを付ける。値は整数で、小さいほうが先に反映される。何も付けなければ 0 で、負の値も使える。たとえば、データベースの移行の Job を、アプリケーションより先に動かしたいときに使う。

```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-wave: "-1"
```

同期の前後に処理を挟むには、リソースに、フック（`argocd.argoproj.io/hook: PreSync` や `PostSync`）のアノテーションを付けて、Job などを同期のタイミングで動かす。

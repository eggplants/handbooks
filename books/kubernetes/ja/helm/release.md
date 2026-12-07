# `helm install` / `helm upgrade` / `helm rollback`: リリースを管理する

公開されているチャートを使って、アプリケーションをクラスターに入れる。値を変えて更新し、問題があれば前のバージョンに戻す。ここでは、軽い Web アプリケーションの podinfo のチャートを使う。

## リポジトリを追加して、チャートを探す

チャートのリポジトリを、名前を付けて追加する。`helm repo update` は、リポジトリの索引を取り直す。

```console
$ helm repo add podinfo https://stefanprodan.github.io/podinfo
"podinfo" has been added to your repositories
$ helm repo update
Hang tight while we grab the latest from your chart repositories...
...Successfully got an update from the "podinfo" chart repository
Update Complete. ⎈Happy Helming!⎈
$ helm search repo podinfo
NAME           	CHART VERSION	APP VERSION	DESCRIPTION
podinfo/podinfo	6.17.0       	6.17.0     	Podinfo Helm chart for Kubernetes
```

`helm search repo` は、追加したリポジトリのチャートを探す。`CHART VERSION` がチャートのバージョンで、`APP VERSION` が、チャートが入れるアプリケーションのバージョンである。公開されているチャートは、<https://artifacthub.io> でも探せる。

チャートが受け取る値は、`helm show values` で見られる。

```console
$ helm show values podinfo/podinfo --version 6.17.0 | sed -n 1,16p
# Default values for podinfo.

replicaCount: 1
logLevel: info
host: #0.0.0.0
backend: #http://backend-podinfo:9898/echo
backends: []

image:
  repository: ghcr.io/stefanprodan/podinfo
  tag: 6.17.0
  pullPolicy: IfNotPresent
  pullSecrets: []

prefix: /
```

## `helm install`: チャートを入れる

`helm install リリース名 チャート` で入れる。`--set` で、値を上書きする。`--namespace` で、入れる名前空間を指定し、`--create-namespace` で、なければ作る。`--version` で、チャートのバージョンを固定する。`--wait` は、リソースの準備ができるまで待つ。

```console
$ helm install web podinfo/podinfo --version 6.17.0 --namespace demo --create-namespace --set replicaCount=2 --wait
NAME: web
LAST DEPLOYED: Mon Dec  7 10:34:12 2026
NAMESPACE: demo
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
NOTES:
1. Get the application URL by running these commands:
  echo "Visit http://127.0.0.1:8080 to use your application"
  kubectl -n demo port-forward deploy/web-podinfo 8080:9898
```

出力の `STATUS: deployed` と `REVISION: 1` がリリースの状態である。`NOTES` は、チャートが作者の指示で出す、使い方のメモである。入れたリソースは `kubectl` で見られる。

```console
$ kubectl get all --namespace demo
NAME                               READY   STATUS    RESTARTS   AGE
pod/web-podinfo-864975cbdc-ngx8w   1/1     Running   0          2s
pod/web-podinfo-864975cbdc-rm9rw   1/1     Running   0          2s

NAME                  TYPE        CLUSTER-IP     EXTERNAL-IP   PORT(S)             AGE
service/web-podinfo   ClusterIP   10.43.67.148   <none>        9898/TCP,9999/TCP   2s

NAME                          READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/web-podinfo   2/2     2            2           2s

NAME                                     DESIRED   CURRENT   READY   AGE
replicaset.apps/web-podinfo-864975cbdc   2         2         2       2s
```

リリースの一覧と、状態、渡した値は `helm` のコマンドで確かめる。

```console
$ helm list --namespace demo
NAME	NAMESPACE	REVISION	UPDATED                                	STATUS  	CHART         	APP VERSION
web 	demo     	1       	2026-12-07 10:34:12.171890936 +0900 JST	deployed	podinfo-6.17.0	6.17.0
$ helm get values web --namespace demo
USER-SUPPLIED VALUES:
replicaCount: 2
```

`helm get values` は、`--set` などで上書きした値だけを出す。チャートの既定の値も含めた全体は、`--all` を付ける。`helm get manifest` は、クラスターに反映したマニフェストを出す。

## `helm upgrade`: 値やチャートを更新する

Pod の数を 3 にして、更新する。`--reuse-values` は、前回のリリースの値を引き継ぐ。付けないと、`--set` で渡さなかった値が、チャートの既定に戻る。

```console
$ helm upgrade web podinfo/podinfo --version 6.17.0 --namespace demo --reuse-values --set replicaCount=3 --wait
Release "web" has been upgraded. Happy Helming!
NAME: web
LAST DEPLOYED: Mon Dec  7 10:34:14 2026
NAMESPACE: demo
STATUS: deployed
REVISION: 2
DESCRIPTION: Upgrade complete
NOTES:
1. Get the application URL by running these commands:
  echo "Visit http://127.0.0.1:8080 to use your application"
  kubectl -n demo port-forward deploy/web-podinfo 8080:9898
$ helm history web --namespace demo
REVISION	UPDATED                 	STATUS    	CHART         	APP VERSION	DESCRIPTION
1       	Mon Dec  7 10:34:12 2026	superseded	podinfo-6.17.0	6.17.0     	Install complete
2       	Mon Dec  7 10:34:14 2026	deployed  	podinfo-6.17.0	6.17.0     	Upgrade complete
```

`REVISION` が 2 になった。値が多いときは、`--set` を並べず、値のファイルを `-f`（`--values`）で渡す。複数の `-f` は、後ろのものが優先される。

```yaml
replicaCount: 3
ui:
  message: hello from Helm
```

```console
$ helm upgrade web podinfo/podinfo --version 6.17.0 --namespace demo -f values-prod.yaml --wait
Release "web" has been upgraded. Happy Helming!
NAME: web
LAST DEPLOYED: Mon Dec  7 10:34:26 2026
NAMESPACE: demo
STATUS: deployed
REVISION: 3
DESCRIPTION: Upgrade complete
NOTES:
1. Get the application URL by running these commands:
  echo "Visit http://127.0.0.1:8080 to use your application"
  kubectl -n demo port-forward deploy/web-podinfo 8080:9898
$ helm get values web --namespace demo
USER-SUPPLIED VALUES:
replicaCount: 3
ui:
  message: hello from Helm
```

リリースがなければ入れ、あれば更新する形は `helm upgrade --install` で書ける。手順を自動化するときに、同じコマンドを何度実行しても、クラスターの最終状態は同じになる（リビジョンの番号は増える）。

## `helm rollback`: 前のリビジョンに戻す

`helm rollback リリース名 リビジョン` で、指定したリビジョンの内容に戻す。

```console
$ helm rollback web 1 --namespace demo --wait
Rollback was a success! Happy Helming!
$ helm history web --namespace demo
REVISION	UPDATED                 	STATUS    	CHART         	APP VERSION	DESCRIPTION
1       	Mon Dec  7 10:34:12 2026	superseded	podinfo-6.17.0	6.17.0     	Install complete
2       	Mon Dec  7 10:34:14 2026	superseded	podinfo-6.17.0	6.17.0     	Upgrade complete
3       	Mon Dec  7 10:34:26 2026	superseded	podinfo-6.17.0	6.17.0     	Upgrade complete
4       	Mon Dec  7 10:34:40 2026	deployed  	podinfo-6.17.0	6.17.0     	Rollback to 1
$ kubectl get deployment web-podinfo --namespace demo
NAME          READY   UP-TO-DATE   AVAILABLE   AGE
web-podinfo   2/2     2            2           30s
```

ロールバックはリビジョン 1 を、新しいリビジョン 4 として反映した。リビジョンの番号は増える一方である。

## 失敗した更新を自動で戻す

`--wait` と `--timeout` で、準備が終わるまでの待ち時間を決められる。`--rollback-on-failure` を付けると、失敗したときに、更新の前の状態へ戻す。存在しないイメージのタグを指定して、更新を失敗させてみる。

```console
$ helm upgrade web podinfo/podinfo --version 6.17.0 --namespace demo --reuse-values --set image.tag=no-such-tag --wait --timeout 40s --rollback-on-failure
level=WARN msg="upgrade failed" name=web error="resource Deployment/demo/web-podinfo not ready. status: InProgress, message: Pending termination: 1\ncontext deadline exceeded"
Error: UPGRADE FAILED: release web failed, and has been rolled back due to rollback-on-failure being set: resource Deployment/demo/web-podinfo not ready. status: InProgress, message: Pending termination: 1
context deadline exceeded
$ helm history web --namespace demo
REVISION	UPDATED                 	STATUS    	CHART         	APP VERSION	DESCRIPTION
1       	Mon Dec  7 10:34:12 2026	superseded	podinfo-6.17.0	6.17.0     	Install complete
2       	Mon Dec  7 10:34:14 2026	superseded	podinfo-6.17.0	6.17.0     	Upgrade complete
3       	Mon Dec  7 10:34:26 2026	superseded	podinfo-6.17.0	6.17.0     	Upgrade complete
4       	Mon Dec  7 10:34:40 2026	superseded	podinfo-6.17.0	6.17.0     	Rollback to 1
5       	Mon Dec  7 10:34:42 2026	failed    	podinfo-6.17.0	6.17.0     	Upgrade "web" failed: resource Deployment/demo/web-podinfo not ready. status: InProgress, message: Pending termination...
6       	Mon Dec  7 10:35:22 2026	deployed  	podinfo-6.17.0	6.17.0     	Rollback to 4
$ kubectl get pods --namespace demo
NAME                           READY   STATUS    RESTARTS   AGE
web-podinfo-864975cbdc-57l2h   1/1     Running   0          11s
web-podinfo-864975cbdc-vv7r4   1/1     Running   0          54s
```

更新は 40 秒で期限を迎えて失敗した（リビジョン 5 の `failed`）。Helm は更新の前の状態を、新しいリビジョン 6（`Rollback to 4`）として反映して、戻した。Pod は前のバージョンに戻っている。

## `helm uninstall`: リリースを消す

```console
$ helm uninstall web --namespace demo
release "web" uninstalled
$ kubectl get all --namespace demo
No resources found in demo namespace.
$ kubectl get namespace demo
NAME   STATUS   AGE
demo   Active   86s
```

`helm uninstall` は、リリースが管理するリソースを消す。`--create-namespace` で作った名前空間は消えずに残る。リリースの記録も消えるので、ロールバックできなくなる。記録を残して、リソースだけを消すには、`--keep-history` を付ける。

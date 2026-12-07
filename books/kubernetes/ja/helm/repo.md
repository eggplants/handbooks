# `helm repo` / `helm push`: チャートを配る

チャートを書いたら、チームの人や、別のクラスターの人が使えるように、どこかに置きたい。置き場所には、二つの形がある。`index.yaml` と `.tgz` を、HTTP のサーバーに置く形と、コンテナレジストリに OCI の成果物として置く形である。

## HTTP のリポジトリ

HTTP のリポジトリは `.tgz` のファイルと、その索引の `index.yaml` を、Web サーバーが配るだけである。`helm create` のひな形のチャートを、リポジトリに置いてみる。

```console
$ helm create hello
Creating hello
$ helm package hello
Successfully packaged chart and saved it to: /home/alice/k8s/hello-0.1.0.tgz
$ mkdir repo
$ mv hello-0.1.0.tgz repo/
$ helm repo index repo --url http://localhost:8099
$ cat repo/index.yaml
apiVersion: v1
entries:
  hello:
  - apiVersion: v2
    appVersion: 1.16.0
    created: "2026-12-07T10:35:47.749084456+09:00"
    description: A Helm chart for Kubernetes
    digest: 9a201f2c326a2cdd30802846911bc5afb312af19dd90ed963c998d68bda6e0ef
    name: hello
    type: application
    urls:
    - http://localhost:8099/hello-0.1.0.tgz
    version: 0.1.0
generated: "2026-12-07T10:35:47.748523489+09:00"
```

`helm repo index` が、ディレクトリの `.tgz` から、`index.yaml` を作る。`--url` は、チャートをダウンロードする場所である。簡単な Web サーバーでディレクトリを配って、リポジトリとして追加する。Web サーバーは動き続けるので、バックグラウンドに置くか、別の端末で動かす。

```console
$ python3 -m http.server 8099 --directory repo
$ helm repo add local http://localhost:8099
"local" has been added to your repositories
$ helm search repo local
NAME       	CHART VERSION	APP VERSION	DESCRIPTION
local/hello	0.1.0        	1.16.0     	A Helm chart for Kubernetes
```

追加したあとは、`helm install` で、リポジトリの名前を付けて使える。

```console
$ helm install demo local/hello --namespace repo-demo --create-namespace --wait
NAME: demo
LAST DEPLOYED: Mon Dec  7 10:35:50 2026
NAMESPACE: repo-demo
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
NOTES:
1. Get the application URL by running these commands:
  export POD_NAME=$(kubectl get pods --namespace repo-demo -l "app.kubernetes.io/name=hello,app.kubernetes.io/instance=demo" -o jsonpath="{.items[0].metadata.name}")
  export CONTAINER_PORT=$(kubectl get pod --namespace repo-demo $POD_NAME -o jsonpath="{.spec.containers[0].ports[0].containerPort}")
  echo "Visit http://127.0.0.1:8080 to use your application"
  kubectl --namespace repo-demo port-forward $POD_NAME 8080:$CONTAINER_PORT
$ helm list --namespace repo-demo
NAME	NAMESPACE	REVISION	UPDATED                               	STATUS  	CHART      	APP VERSION
demo	repo-demo	1       	2026-12-07 10:35:50.88707048 +0900 JST	deployed	hello-0.1.0	1.16.0
$ helm uninstall demo --namespace repo-demo
release "demo" uninstalled
```

チャートを更新して、新しい `.tgz` を置いたら、`helm repo index` で、索引を作り直す。利用する側は `helm repo update` で索引を取り直して、新しいバージョンを見つける。

## OCI のレジストリ

Helm はチャートを、コンテナイメージと同じ、OCI のレジストリに置ける。専用の索引は要らず、チャートは `oci://レジストリ/パス/チャート名` で指す。ここでは、手元で動かしたレジストリ（`localhost:5000`）で試す。このレジストリは TLS を使わないので、Helm のコマンドに `--plain-http` を付けて、HTTP で接続している。TLS のあるレジストリでは、付けない。

```console
$ docker run -d --name oci-registry -p 127.0.0.1:5000:5000 registry:2 > /dev/null
$ helm push repo/hello-0.1.0.tgz oci://localhost:5000/charts --plain-http
Pushed: localhost:5000/charts/hello:0.1.0
Digest: sha256:d7555060bba8a605acbc4e9e1c5d12ec4393bca3b7b33904bf4cf289689410fe
```

`helm push` で、チャートの名前とバージョンが、レジストリに登録された。チャートの情報は `helm show chart` で読める。`helm install` には、`oci://` の URL と `--version` を渡す。

```console
$ helm show chart oci://localhost:5000/charts/hello --version 0.1.0 --plain-http
Pulled: localhost:5000/charts/hello:0.1.0
Digest: sha256:d7555060bba8a605acbc4e9e1c5d12ec4393bca3b7b33904bf4cf289689410fe
apiVersion: v2
appVersion: 1.16.0
description: A Helm chart for Kubernetes
name: hello
type: application
version: 0.1.0
$ helm install demo oci://localhost:5000/charts/hello --version 0.1.0 --plain-http --namespace oci-demo --create-namespace --wait
Pulled: localhost:5000/charts/hello:0.1.0
Digest: sha256:d7555060bba8a605acbc4e9e1c5d12ec4393bca3b7b33904bf4cf289689410fe
NAME: demo
LAST DEPLOYED: Mon Dec  7 10:36:00 2026
NAMESPACE: oci-demo
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
NOTES:
1. Get the application URL by running these commands:
  export POD_NAME=$(kubectl get pods --namespace oci-demo -l "app.kubernetes.io/name=hello,app.kubernetes.io/instance=demo" -o jsonpath="{.items[0].metadata.name}")
  export CONTAINER_PORT=$(kubectl get pod --namespace oci-demo $POD_NAME -o jsonpath="{.spec.containers[0].ports[0].containerPort}")
  echo "Visit http://127.0.0.1:8080 to use your application"
  kubectl --namespace oci-demo port-forward $POD_NAME 8080:$CONTAINER_PORT
$ helm list --namespace oci-demo
NAME	NAMESPACE	REVISION	UPDATED                                	STATUS  	CHART      	APP VERSION
demo	oci-demo 	1       	2026-12-07 10:36:00.011964451 +0900 JST	deployed	hello-0.1.0	1.16.0
$ helm uninstall demo --namespace oci-demo
release "demo" uninstalled
```

OCI のレジストリは `helm repo add` で追加しない。チャートのたびに、`oci://` の URL を指定する。認証が要るレジストリには、`helm registry login レジストリのドメイン` で、先にログインする。Helm 4 ではログインに URL でなく、ドメイン名を渡す。

## 配る前に

`helm package --sign` で、チャートに署名をつけられる。署名は、チャートが改ざんされていないことを、利用する側が `helm install --verify` で確かめるために使う。公開したチャートは<https://artifacthub.io> に登録すると、ほかの人が探せるようになる。`--verify` で確かめるには、署名した人の公開鍵が `--keyring` で指定した鍵の置き場所に必要である。

# `helm create` / `helm template`: チャートを書く

自分のアプリケーションを、Helm のチャートにする。マニフェストの値を `values.yaml` に出して、環境ごとに差し替えられるようにする。チャートはディレクトリである。`helm create` が、ひな形を作る。

## チャートの構成

```console
$ helm create hello
Creating hello
$ find hello -type f | sort
hello/Chart.yaml
hello/.helmignore
hello/templates/deployment.yaml
hello/templates/_helpers.tpl
hello/templates/hpa.yaml
hello/templates/httproute.yaml
hello/templates/ingress.yaml
hello/templates/NOTES.txt
hello/templates/serviceaccount.yaml
hello/templates/service.yaml
hello/templates/tests/test-connection.yaml
hello/values.yaml
```

| ファイル | 内容 |
|---|---|
| `Chart.yaml` | チャートの名前、バージョン、説明 |
| `values.yaml` | チャートが受け取る値と、その既定値 |
| `templates/` | マニフェストのテンプレート |
| `templates/_helpers.tpl` | テンプレートから呼び出す、共通の部品 |
| `templates/NOTES.txt` | インストール後に表示するメモ |
| `templates/tests/` | `helm test` で動かす、確認用のリソース |
| `.helmignore` | チャートにまとめないファイル |

`helm create` のひな形は Deployment、Service、Ingress、HPA など、一通りを含んでいて、読むには大きい。ここでは、仕組みを見るために、`templates/` の中身を消して、小さいチャートを書き直す。

```console
$ rm -r hello/templates
$ mkdir hello/templates
```

`Chart.yaml` に、チャートの情報を書く。`version` はチャートのバージョン、`appVersion` は、チャートが入れるアプリケーションのバージョンである。

```yaml
apiVersion: v2
name: hello
description: A small nginx chart
type: application
version: 0.1.0
appVersion: "1.29"
```

`values.yaml` に、既定の値を書く。

```yaml
replicaCount: 1
image:
  repository: nginx
  tag: "1.29"
service:
  port: 80
resources: {}
```

## テンプレートを書く

テンプレートは Go のテンプレートの記法で、値を差し込む場所を `{{ … }}` で書く。`.Values` は `values.yaml` の値、`.Release` はリリースの情報（名前、名前空間など）、`.Chart` は `Chart.yaml` の内容である。

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-hello
  labels:
    app.kubernetes.io/name: hello
    app.kubernetes.io/instance: {{ .Release.Name }}
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      app.kubernetes.io/name: hello
      app.kubernetes.io/instance: {{ .Release.Name }}
  template:
    metadata:
      labels:
        app.kubernetes.io/name: hello
        app.kubernetes.io/instance: {{ .Release.Name }}
    spec:
      containers:
        - name: nginx
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
          {{- with .Values.resources }}
          resources:
            {{- toYaml . | nindent 12 }}
          {{- end }}
```

```yaml
apiVersion: v1
kind: Service
metadata:
  name: {{ .Release.Name }}-hello
spec:
  selector:
    app.kubernetes.io/name: hello
    app.kubernetes.io/instance: {{ .Release.Name }}
  ports:
    - port: {{ .Values.service.port }}
      targetPort: 80
```

`{{-` の `-` はその前の空白と改行を取り除く記法である。`with .Values.resources` は `resources` が空でないときだけ、中を出力する。`toYaml . | nindent 12` は値を YAML にして、12 文字ぶんインデントして、改行から始める。値が `{}` の既定では `resources` の行が出ない。

## `helm template` と `helm lint`: 作る前に確かめる

`helm template` は、クラスターに何もせず、テンプレートを展開して、マニフェストを出力する。`リリース名` と `チャートのパス` を渡す。

```console
$ helm template demo ./hello
---
# Source: hello/templates/service.yaml
apiVersion: v1
kind: Service
metadata:
  name: demo-hello
spec:
  selector:
    app.kubernetes.io/name: hello
    app.kubernetes.io/instance: demo
  ports:
    - port: 80
      targetPort: 80

---
# Source: hello/templates/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: demo-hello
  labels:
    app.kubernetes.io/name: hello
    app.kubernetes.io/instance: demo
spec:
  replicas: 1
  selector:
    matchLabels:
      app.kubernetes.io/name: hello
      app.kubernetes.io/instance: demo
  template:
    metadata:
      labels:
        app.kubernetes.io/name: hello
        app.kubernetes.io/instance: demo
    spec:
      containers:
        - name: nginx
          image: "nginx:1.29"
```

`--set` や `-f` で値を変えると、変わった結果が見える。`--show-only` は、指定したテンプレートだけを出す。

```console
$ helm template demo ./hello --set replicaCount=3 --set resources.requests.cpu=100m --show-only templates/deployment.yaml
---
# Source: hello/templates/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: demo-hello
  labels:
    app.kubernetes.io/name: hello
    app.kubernetes.io/instance: demo
spec:
  replicas: 3
  selector:
    matchLabels:
      app.kubernetes.io/name: hello
      app.kubernetes.io/instance: demo
  template:
    metadata:
      labels:
        app.kubernetes.io/name: hello
        app.kubernetes.io/instance: demo
    spec:
      containers:
        - name: nginx
          image: "nginx:1.29"
          resources:
            requests:
              cpu: 100m
```

`resources` に値を渡したので、`resources` のブロックが出て、`replicas` が 3 になった。`helm lint` は、チャートの書き方を点検する。

```console
$ helm lint hello
==> Linting hello
[INFO] Chart.yaml: icon is recommended

1 chart(s) linted, 0 chart(s) failed
```

テンプレートに間違いがあれば、`helm template` がエラーにする。存在しない値を、入れ子で参照すると、次のようになる。

```console
$ sed -i 's/.Values.image.repository/.Values.imag.repository/' hello/templates/deployment.yaml
$ helm template demo ./hello
Error: hello/templates/deployment.yaml:22:28
  executing "hello/templates/deployment.yaml" at <.Values.imag.repository>:
    nil pointer evaluating interface {}.repository

Use --debug flag to render out invalid YAML
$ sed -i 's/.Values.imag.repository/.Values.image.repository/' hello/templates/deployment.yaml
```

エラーに、ファイルの名前と行、間違った式が出る。`.Values.imag` は存在せず、その下の `repository` を読もうとして失敗した。

## `helm install` と `helm package`

作ったチャートはそのまま `helm install リリース名 ./hello` で入れられる。配るときは、`helm package` で、`.tgz` のファイルにまとめる。ファイル名は `チャート名-バージョン.tgz` である。

```console
$ helm package hello
Successfully packaged chart and saved it to: /home/alice/k8s/hello-0.1.0.tgz
```

## 依存するチャート

チャートが、別のチャートに依存するときは、`Chart.yaml` の `dependencies` に書く。ここでは、`podinfo` のチャートを、`hello` から使う。

```yaml
apiVersion: v2
name: hello
description: A small nginx chart
type: application
version: 0.1.0
appVersion: "1.29"
dependencies:
  - name: podinfo
    version: 6.17.0
    repository: https://stefanprodan.github.io/podinfo
```

`helm dependency update` は、依存するチャートを、`charts/` にダウンロードする。取得したバージョンは `Chart.lock` に記録される。

```console
$ helm dependency update hello
Getting updates for unmanaged Helm repositories...
...Successfully got an update from the "https://stefanprodan.github.io/podinfo" chart repository
Saving 1 charts
Downloading podinfo from repo https://stefanprodan.github.io/podinfo
Deleting outdated charts
$ helm dependency list hello
NAME   	VERSION	REPOSITORY                            	STATUS
podinfo	6.17.0 	https://stefanprodan.github.io/podinfo	ok
$ ls hello hello/charts
hello:
Chart.lock
charts
Chart.yaml
templates
values.yaml

hello/charts:
podinfo-6.17.0.tgz
```

依存先のチャートに値を渡すには、`values.yaml` に、依存先のチャートの名前（`podinfo`）をキーにして、`podinfo:` の下に値を書く。次の例では同じ値を `--set podinfo.replicaCount=2` で渡している。`helm template` の結果は `hello` と `podinfo` の両方のリソースを含み、`podinfo` の Deployment の `replicas` が 2 になる。`kind: Pod` は、`helm test` で使うテスト用の Pod である。

```console
$ helm template demo ./hello --set podinfo.replicaCount=2 | grep -E '^# Source|^kind:|replicas:'
# Source: hello/charts/podinfo/templates/service.yaml
kind: Service
# Source: hello/templates/service.yaml
kind: Service
# Source: hello/charts/podinfo/templates/deployment.yaml
kind: Deployment
  replicas: 2
# Source: hello/templates/deployment.yaml
kind: Deployment
  replicas: 1
# Source: hello/charts/podinfo/templates/tests/grpc.yaml
kind: Pod
# Source: hello/charts/podinfo/templates/tests/jwt.yaml
kind: Pod
# Source: hello/charts/podinfo/templates/tests/service.yaml
kind: Pod
```

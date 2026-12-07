# マニフェストで状態を宣言する

`kubectl create deployment` や `kubectl scale` は、すぐに結果が出るので、試すには手軽である。ただし、あとから「このクラスターの Deployment は、どんな設定で作ったのか」と問われたとき、答えはクラスターの中にしかない。同じものを別のクラスターに作り直したり、変更を人にレビューしてもらったりするには、状態をファイルに書いておく必要がある。この状態を書いたファイルを、マニフェストと呼ぶ。

マニフェストは YAML（または JSON）で書く。`kubectl apply` に渡すと、書いた状態が、クラスターの望ましい状態になる。

![マニフェストの spec を apply すると、クラスターが status に現在の状態を書き込む](../images/spec-status.svg)

## マニフェストの構成

nginx の Pod を 2 つ動かす Deployment のマニフェストを書く。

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

自分で書く最上位のキーは四つある（`status` は Kubernetes が書く）。

| キー | 内容 |
|---|---|
| `apiVersion` | リソースの種類が属する API グループとバージョン。Deployment は `apps/v1`。Pod や Service のように、グループを持たないものは `v1` |
| `kind` | リソースの種類 |
| `metadata` | 名前、名前空間、ラベルなど、リソースを識別する情報 |
| `spec` | 望ましい状態。書く内容は `kind` ごとに違う |

Deployment の `spec` には Pod の数（`replicas`）と、Pod を選ぶ条件（`selector`）と、作る Pod のひな形（`template`）を書く。`template` の中身は Pod のマニフェストの `metadata` と `spec` と同じ形である。

## 書いた状態を反映して、読み戻す

`kubectl apply -f` でファイルを反映する。反映した結果は `kubectl get -o yaml` で YAML として読み戻せる。

```console
$ kubectl apply -f web.yaml
deployment.apps/web created
$ kubectl get deployment web -o yaml | sed -n '/^spec:/,$p'
spec:
  progressDeadlineSeconds: 600
  replicas: 2
  revisionHistoryLimit: 10
  selector:
    matchLabels:
      app: web
  strategy:
    rollingUpdate:
      maxSurge: 25%
      maxUnavailable: 25%
    type: RollingUpdate
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
      - image: nginx:1.29
        imagePullPolicy: IfNotPresent
        name: nginx
        resources: {}
        terminationMessagePath: /dev/termination-log
        terminationMessagePolicy: File
      dnsPolicy: ClusterFirst
      restartPolicy: Always
      schedulerName: default-scheduler
      securityContext: {}
      terminationGracePeriodSeconds: 30
status:
  availableReplicas: 2
  conditions:
  - lastTransitionTime: "2026-12-07T01:08:48Z"
    lastUpdateTime: "2026-12-07T01:08:48Z"
    message: Deployment has minimum availability.
    reason: MinimumReplicasAvailable
    status: "True"
    type: Available
  - lastTransitionTime: "2026-12-07T01:08:48Z"
    lastUpdateTime: "2026-12-07T01:08:48Z"
    message: ReplicaSet "web-689b9bdbdd" has successfully progressed.
    reason: NewReplicaSetAvailable
    status: "True"
    type: Progressing
  observedGeneration: 1
  readyReplicas: 2
  replicas: 2
  terminatingReplicas: 0
  updatedReplicas: 2
```

読み戻した YAML には、`spec` に書かなかった項目が加わっている。`strategy` や `revisionHistoryLimit` は書かなかったので、Kubernetes が既定値を補った。`status` は Kubernetes が現在の状態を書き込んだ部分で、2 つのうち 2 つの Pod が準備できていることが読み取れる。

## YAML の書き方

YAML はインデント（空白。タブは使えない）で入れ子を表し、`キー: 値` と、`-` で始まる行のリストを組み合わせて書く。`#` から行末まではコメントである。1 つのファイルに複数のリソースを書くときは、`---` だけの行で区切る。

**書いた値の型は、Kubernetes が期待する型と一致していなければならない。** 環境変数の値は文字列でなければならず、数値のつもりで `value: 80` と書くとエラーになる。文字列にするには、`value: "80"` のように引用符で囲む。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: env-test
spec:
  containers:
    - name: nginx
      image: nginx:1.29
      env:
        - name: PORT
          value: 80
```

```console
$ kubectl apply -f pod-env.yaml
Error from server (BadRequest): error when creating "pod-env.yaml": Pod in version "v1" cannot be handled as a Pod: json: cannot unmarshal number into Go struct field EnvVar.spec.containers.env.value of type string
```

エラーメッセージの末尾に、`value` が数値であって文字列でないことが書かれている。`true` や `yes` のように、YAML が真偽値と解釈する語も、文字列として渡したいときは引用符で囲む。

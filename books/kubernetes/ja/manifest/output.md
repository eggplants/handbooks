# `-o` / `-l` / `--sort-by`: 出力を整える

`kubectl get` の既定の表は、人間が目で見るには十分でも、スクリプトに渡したり、特定の値だけを取り出したりするには足りない。表の形を変える、必要なものだけに絞る、並べ替える。この三つを、オプションで指定する。変化を見続ける `-w` もここで説明する。

この節の例では nginx の Pod を 3 つ動かす Deployment を使う。

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=3
deployment.apps/web created
```

## `-o`: 出力の形式を選ぶ

`-o`（`--output`）で、出力の形式を選ぶ。

| 形式 | 出力 |
|---|---|
| 指定なし | 人間が読む表 |
| `wide` | 表に列を足したもの（Pod の IP アドレスとノードなど） |
| `yaml` / `json` | リソースの全体 |
| `name` | `種類/名前` の形の名前だけ |
| `jsonpath=テンプレート` | 値を取り出す |
| `custom-columns=列の定義` | 列を自分で決めた表 |
| `go-template=テンプレート` | Go のテンプレートで整形する |

`-o name` は、1 行に 1 つ、`pod/名前` の形で出力する。ほかのコマンドに渡す名前を作るのに向く。

```console
$ kubectl get pods -o name
pod/web-689b9bdbdd-bzndm
pod/web-689b9bdbdd-jbxjz
pod/web-689b9bdbdd-pdbvw
```

## `-o jsonpath`: 値だけを取り出す

`-o jsonpath` は、JSON の中の場所を指定して、値だけを取り出す。`kubectl get` で複数のリソースを出すときの JSON は、`items` に並ぶので、`.items[*]` で全件を指す。

```console
$ kubectl get pods -o jsonpath='{.items[*].metadata.name}'
web-689b9bdbdd-bzndm web-689b9bdbdd-jbxjz web-689b9bdbdd-pdbvw
```

1 つのリソースなら、直接フィールドを指せる。

```console
$ kubectl get deployment web -o jsonpath='{.spec.template.spec.containers[0].image}'
nginx:1.29
```

`{range}` と `{end}` で、リソースごとに繰り返せる。`{"\t"}` はタブ、`{"\n"}` は改行である。

```console
$ kubectl get pods -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.status.podIP}{"\n"}{end}'
web-689b9bdbdd-bzndm	10.42.0.52
web-689b9bdbdd-jbxjz	10.42.0.51
web-689b9bdbdd-pdbvw	10.42.0.53
```

## `-o custom-columns`: 列を自分で決める

`-o custom-columns` は、`列の名前:JSON の場所` をコンマで並べて、表を作る。JSON の場所は `jsonpath` と同じ書き方だが、`.items[*]` は書かない。

```console
$ kubectl get pods -o custom-columns=NAME:.metadata.name,NODE:.spec.nodeName,IMAGE:.spec.containers[0].image
NAME                   NODE    IMAGE
web-689b9bdbdd-bzndm   node1   nginx:1.29
web-689b9bdbdd-jbxjz   node1   nginx:1.29
web-689b9bdbdd-pdbvw   node1   nginx:1.29
```

## `-l` / `--field-selector`: 絞り込む

ラベルで絞る `-l` は[「ラベルとセレクター」](labels.md)で説明した。`--field-selector` はラベルではなく、リソースのフィールドの値で絞る。`kube-system` の Pod のうち、`Running` でないものを探す。

```console
$ kubectl get pods -n kube-system --field-selector status.phase!=Running
NAME                                 READY   STATUS      RESTARTS        AGE
helm-install-gateway-api-crd-79wmj   0/1     Completed   0               3m48s
helm-install-traefik-crd-tlhlp       0/1     Completed   0               3m48s
helm-install-traefik-xrql7           0/1     Completed   1 (3m38s ago)   3m48s
```

`helm-install-` で始まる Pod は処理を終えた Job の Pod で、`Succeeded` の状態である。`kubectl get` の `STATUS` の列では `Completed` と表示される。`--field-selector` に使えるフィールドはリソースの種類ごとに決まっている。Pod では `metadata.name`、`metadata.namespace`、`spec.nodeName`、`status.phase` などである。

## `--sort-by`: 並べ替える

`kubectl get` の一覧は名前の順に並ぶ。`--sort-by` に JSON の場所を渡すと、その値で並べ替える。Pod を、作られた順に並べる。

```console
$ kubectl run c --image=nginx:1.29
pod/c created
$ kubectl run b --image=nginx:1.29
pod/b created
$ kubectl run a --image=nginx:1.29
pod/a created
$ kubectl get pods -l '!app'
NAME   READY   STATUS              RESTARTS   AGE
a      0/1     ContainerCreating   0          0s
b      1/1     Running             0          1s
c      1/1     Running             0          2s
$ kubectl get pods -l '!app' --sort-by=.metadata.creationTimestamp
NAME   READY   STATUS              RESTARTS   AGE
c      1/1     Running             0          2s
b      1/1     Running             0          1s
a      0/1     ContainerCreating   0          0s
```

最初の一覧は名前の順（`a`、`b`、`c`）で、2 つめは作った順（`c`、`b`、`a`）である。`-l '!app'` は、`app` ラベルを持たない Pod、つまり、`kubectl run` で作った 3 つの Pod だけに絞る条件である。

## `-w`: 変化を見続ける

`-w`（`--watch`）を付けると、一覧を表示したあとも終了せず、リソースが変わるたびに行を足していく。Ctrl+C で止める。別の端末で Pod の数を増やすと、新しい Pod が `Pending`、`ContainerCreating`、`Running` と進む様子が流れる。

```console
$ kubectl get pods -l app=web -w
NAME                   READY   STATUS    RESTARTS   AGE
web-689b9bdbdd-bzndm   1/1     Running   0          3s
web-689b9bdbdd-jbxjz   1/1     Running   0          3s
web-689b9bdbdd-pdbvw   1/1     Running   0          3s
web-689b9bdbdd-s5rkl   0/1     Pending   0          0s
web-689b9bdbdd-s5rkl   0/1     Pending   0          0s
web-689b9bdbdd-s5rkl   0/1     ContainerCreating   0          0s
web-689b9bdbdd-s5rkl   0/1     ContainerCreating   0          1s
web-689b9bdbdd-s5rkl   1/1     Running             0          1s
```

上の出力は `kubectl scale deployment web --replicas=4` を別の端末で実行したときの変化である。Pod が更新されるたびに、同じ Pod の行が何度も出ることがある。`--watch-only` を付けると、最初の一覧を省いて、変化だけを出す。

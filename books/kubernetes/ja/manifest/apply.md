# `kubectl apply` / `kubectl diff`: 宣言した状態を反映する

マニフェストの `replicas` を 2 から 3 に書き換えて、クラスターに反映したい。作ったときと同じコマンドを、もう一度実行すればよい。`kubectl apply` は、リソースがなければ作り、あれば書いた内容に合わせて更新する。

## `kubectl apply -f`: 作成も更新も同じコマンドで

前の節と同じ Deployment のマニフェストを用意する。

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

```console
$ kubectl apply -f web.yaml
deployment.apps/web created
$ kubectl apply -f web.yaml
deployment.apps/web unchanged
```

1 回目は `created`、内容を変えずにもう一度実行すると `unchanged` になる。ファイルもクラスターも変えずに同じコマンドを繰り返しても、結果は変わらない。

`-f` にはファイルのほかに、ディレクトリ（中の `.yaml`、`.yml`、`.json` をすべて反映する）、URL、標準入力（`-f -`）を渡せる。ディレクトリの下のサブディレクトリまで読むときは `-R` を付ける。

`kubectl create -f` も、マニフェストからリソースを作る。ただし、すでにあるリソースの更新はできず、エラーになる。

```console
$ kubectl create -f web.yaml
Error from server (AlreadyExists): error when creating "web.yaml": deployments.apps "web" already exists
```

## `kubectl diff`: 反映する前に差分を見る

`replicas` を 3 に書き換える。`kubectl apply` の前に `kubectl diff` を実行すると、クラスターの今の状態と、反映したあとの状態の差分が見られる。

```console
$ sed -i 's/replicas: 2/replicas: 3/' web.yaml
$ kubectl diff -f web.yaml
diff -u -N /tmp/LIVE-2807675388/apps.v1.Deployment.default.web /tmp/MERGED-1801688861/apps.v1.Deployment.default.web
--- /tmp/LIVE-2807675388/apps.v1.Deployment.default.web	2026-12-07 10:08:52.303697615 +0900
+++ /tmp/MERGED-1801688861/apps.v1.Deployment.default.web	2026-12-07 10:08:52.303697615 +0900
@@ -6,14 +6,14 @@
     kubectl.kubernetes.io/last-applied-configuration: |
       {"apiVersion":"apps/v1","kind":"Deployment","metadata":{"annotations":{},"name":"web","namespace":"default"},"spec":{"replicas":2,"selector":{"matchLabels":{"app":"web"}},"template":{"metadata":{"labels":{"app":"web"}},"spec":{"containers":[{"image":"nginx:1.29","name":"nginx"}]}}}}
   creationTimestamp: "2026-12-07T01:08:52Z"
-  generation: 1
+  generation: 2
   name: web
   namespace: default
   resourceVersion: "1516"
   uid: dde3f811-928b-44d1-8b1d-f061243fc234
 spec:
   progressDeadlineSeconds: 600
-  replicas: 2
+  replicas: 3
   revisionHistoryLimit: 10
   selector:
     matchLabels:
```

`-` が今の状態、`+` が反映したあとの状態である。`replicas` のほかに `generation` の値も変わっている。`generation` は、`spec` を更新するたびに Kubernetes が増やすカウンターである。`kubectl diff` は、差分があれば終了ステータス 1 で、なければ 0 で終わる。差分を確かめてから反映する手順を、スクリプトに組み込める。

`--dry-run=server` は、反映を API サーバーに依頼して、検証だけをして保存しない。`kubectl diff` と同じように、実際には変更しない。

```console
$ kubectl apply -f web.yaml --dry-run=server
deployment.apps/web configured (server dry run)
$ kubectl apply -f web.yaml
deployment.apps/web configured
```

## 書いていないフィールドの扱い

`kubectl apply` は前回の `kubectl apply` で渡した内容を、リソースの `kubectl.kubernetes.io/last-applied-configuration` というアノテーションに記録する。次の `kubectl apply` では、前回の記録と、今回のファイルと、クラスターの今の値を比べて、変更する部分を決める。

- 今回のファイルに書いてあるフィールドは、クラスターの今の値と違っていれば、ファイルの値に書き換える。
- 前回は書いてあって、今回のファイルから消したフィールドは、クラスターからも消す。
- 前回も今回も書いていないフィールドは、触らない。

**ファイルに書いたフィールドは、ほかの手段で変更しても、次の `kubectl apply` でファイルの値に戻る。** `kubectl scale` で `replicas` を 5 にしても、ファイルに `replicas: 3` と書いてあれば、次の `kubectl apply` で 3 に戻る。

```console
$ kubectl scale deployment web --replicas=5
deployment.apps/web scaled
$ kubectl apply -f web.yaml
deployment.apps/web configured
$ kubectl get deployment web -o jsonpath='{.spec.replicas}'
3
```

ファイルから `replicas` を消すと、前回は書いてあって今回は書いていないので、`replicas` はクラスターからも消える。`replicas` を省略したときの既定値は 1 なので、Pod の数は 1 になる。

```console
$ sed -i '/replicas: 3/d' web.yaml
$ kubectl apply -f web.yaml
deployment.apps/web configured
$ kubectl get deployment web -o jsonpath='{.spec.replicas}'
1
```

そのあとで `kubectl scale` を使うと、`replicas` はもうファイルに書かれていないので、`kubectl apply` は 5 を触らない。HPA のように、ほかの仕組みが Pod の数を変えるときは、マニフェストに `replicas` を書かない。HPA は[「`kubectl autoscale`: 負荷に応じて Pod を増やす」](../scheduling/autoscale.md)で説明する。

```console
$ kubectl scale deployment web --replicas=5
deployment.apps/web scaled
$ kubectl apply -f web.yaml
deployment.apps/web unchanged
$ kubectl get deployment web -o jsonpath='{.spec.replicas}'
5
```

## `--server-side`: フィールドの書き手をサーバーが管理する

ここまでの `kubectl apply` は前回の内容をアノテーションに残し、`kubectl` が差分を計算していた。`--server-side` を付けると、差分の計算を API サーバーに任せる。API サーバーはフィールドごとに、値を書いたもの（フィールドマネージャー）を記録する。

別のフィールドマネージャーが書いたフィールドを、`kubectl apply --server-side` で書き換えようとすると、衝突として知らされる。いまの `replicas` は、直前の `kubectl scale` が 5 に書いたものである。ファイルに `replicas: 3` を書き足して、サーバーサイド適用を試す。

```console
$ sed -i 's/^spec:/spec:\n  replicas: 3/' web.yaml
$ kubectl apply --server-side -f web.yaml
error: Apply failed with 1 conflict: conflict with "kubectl" with subresource "scale" using apps/v1: .spec.replicas
Please review the fields above--they currently have other managers. Here
are the ways you can resolve this warning:
* If you intend to manage all of these fields, please re-run the apply
  command with the `--force-conflicts` flag.
* If you do not intend to manage all of the fields, please edit your
  manifest to remove references to the fields that should keep their
  current managers.
* You may co-own fields by updating your manifest to match the existing
  value; in this case, you'll become the manager if the other manager(s)
  stop managing the field (remove it from their configuration).
See https://kubernetes.io/docs/reference/using-api/server-side-apply/#conflicts
```

メッセージは、`replicas` のフィールドマネージャーが `kubectl`（`scale` サブリソース）だと報告している。ファイルの値で上書きしてよいときは、`--force-conflicts` を付ける。フィールドマネージャーはこのマニフェストの適用に移る。

```console
$ kubectl apply --server-side --force-conflicts -f web.yaml
deployment.apps/web serverside-applied
$ kubectl get deployment web -o jsonpath='{.spec.replicas}'
3
```

アノテーションに入りきらない大きなリソースも、`--server-side` なら適用できる。Argo CD のインストールがこの方法を使う。[「Argo CD の導入」](../argocd/install.md)で説明する。

## `kubectl edit` / `kubectl patch`: マニフェストを経由せずに直す

ファイルを経由せずに、クラスターのリソースを直接書き換える方法もある。`kubectl edit` は、リソースを `$EDITOR` で開き、保存した内容を反映する。ここでは、対話なしで試すために、エディターの代わりに `sed` を指定している。

```console
$ EDITOR="sed -i 's/replicas: 3/replicas: 2/'" kubectl edit deployment web
deployment.apps/web edited
$ kubectl get deployment web -o jsonpath='{.spec.replicas}'
2
```

`kubectl patch` は、変更したい部分だけを JSON で渡す。

```console
$ kubectl patch deployment web -p '{"spec":{"replicas":3}}'
deployment.apps/web patched
$ kubectl get deployment web -o jsonpath='{.spec.replicas}'
3
```

どちらも手元のマニフェストには反映されない。ファイルとクラスターが食い違うので、あとで `kubectl apply` をしたときに、ファイルに書いてあるフィールドは、ファイルの値で上書きされる。変更を残すなら、ファイルを直して `kubectl apply` する。

## `kubectl delete -f`: マニフェストのリソースを削除する

`kubectl delete` に `-f` を渡すと、ファイルに書いてあるリソースを削除する。

```console
$ kubectl delete -f web.yaml
deployment.apps "web" deleted from default namespace
```

# `kubectl` と `jq` で一覧を加工する

`kubectl get` の表は一覧するには足りる。ただ、「再起動した Pod だけ」「ノードごとの Pod の数」のように、条件で絞ったり、集計したりするには向かない。`-o json` で出力させて、`jq` で加工すれば、どちらもできる。`jq` は、JSON を、コマンドラインで加工するツールである。

この節の例は次の 3 つ（Deployment が 2 つと、Pod が 1 つ）を動かしたクラスターで試している。出力には、k3s が最初から動かしている Pod も含まれる。

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=3
deployment.apps/web created
$ kubectl create deployment api --image=nginx:1.28 --replicas=2
deployment.apps/api created
$ kubectl run crash --image=busybox:1.37 -- sh -c 'exit 1'
pod/crash created
```

## 再起動した Pod を探す

困りごと: 全部の名前空間の Pod から、一度でも再起動したものを、再起動の回数つきで見つけたい。

```console
$ kubectl get pods -A -o json | jq -r '.items[] | select(.status.containerStatuses[0].restartCount > 0) | "\(.metadata.namespace)/\(.metadata.name)\t\(.status.containerStatuses[0].restartCount)"'
default/crash	2
kube-system/helm-install-traefik-xrql7	1
```

`-o json` が、リソースの一覧を、`items` の配列として出力する。`jq` の `.items[]` で配列を 1 件ずつ取り出し、`select(…)` で条件に合うものだけを通す。`"\(…)"` は、値を文字列に埋め込む書き方である。`-r` は、文字列の引用符を付けずに出力する指定である。

注意することは二つある。`.status.containerStatuses[0]` は、最初のコンテナだけを見る。コンテナが複数ある Pod は、`.status.containerStatuses[]` で全部を調べる。また、まだ起動していない Pod は `containerStatuses` を持たないので、条件に合わず、静かに除外される。

## ノードごとの Pod の数

困りごと: どのノードに、Pod が何個乗っているかを知りたい。

```console
$ kubectl get pods -A -o json | jq -r '.items | group_by(.spec.nodeName)[] | "\(.[0].spec.nodeName)\t\(length)"'
node1	14
```

`group_by(.spec.nodeName)` は、配列を、ノードの名前ごとの配列に分ける。このクラスターはノードが 1 台なので、結果も 1 行になる。ノードが複数あれば、ノードごとに 1 行ずつ出る。グループの先頭の要素 `.[0]` からノードの名前を、`length` から Pod の数を取る。

## 使っているイメージの一覧

困りごと: クラスターで動いているイメージを、使っている数の多い順に並べたい。

```console
$ kubectl get pods -A -o json | jq -r '[.items[].spec.containers[].image] | group_by(.) | map({image: .[0], count: length}) | sort_by(-.count)[] | "\(.count)\t\(.image)"'
3	nginx:1.29
3	rancher/klipper-helm:v0.13.3-build20261021
2	nginx:1.28
2	rancher/klipper-lb:v0.4.17
1	busybox:1.37
1	rancher/local-path-provisioner:v0.0.37
1	rancher/mirrored-coredns-coredns:1.14.7
1	rancher/mirrored-library-traefik:3.7.15
1	rancher/mirrored-metrics-server:v0.9.0
```

全 Pod の全コンテナのイメージを、1 つの配列に集めて、同じイメージごとにグループにして、数えている。`sort_by(-.count)` は、数の多い順に並べる。`jsonpath` には、グループ化と並べ替えの機能がないので、これと同じ集計を `jsonpath` だけで書くことはできない。集計や条件は `jq`、値を取り出すだけなら `jsonpath` と、使い分ける。

## `requests` のないコンテナを探す

困りごと: CPU の `requests` を決めていないコンテナを、洗い出したい。

```console
$ kubectl get pods -A -o json | jq -r '.items[] | .metadata as $m | .spec.containers[] | select(.resources.requests.cpu == null) | "\($m.namespace)/\($m.name)/\(.name)"'
default/api-778c4fcf69-pxrvr/nginx
default/api-778c4fcf69-ss5ml/nginx
default/crash/crash
default/web-689b9bdbdd-bx5qr/nginx
default/web-689b9bdbdd-l7hfp/nginx
default/web-689b9bdbdd-s5rlg/nginx
kube-system/local-path-provisioner-56c6584955-t8ck5/local-path-provisioner
kube-system/svclb-traefik-0468dc76-4vt8n/lb-tcp-80
kube-system/svclb-traefik-0468dc76-4vt8n/lb-tcp-443
kube-system/traefik-68df944ff7-lkx5q/traefik
```

`.metadata as $m` で、Pod のメタデータを変数に取っておき、コンテナごとの繰り返しの中で使っている。この結果が `requests` の見直しの候補になる。

## 名前の一覧を、別のコマンドに渡す

`-o name` は、1 行に 1 つ、`種類/名前` の形で出力する。この形は `xargs` に渡すのに向く。`web` の Pod ごとに、ログの最後の 1 行を出す。

```console
$ kubectl get pods -l app=web -o name | xargs -n1 kubectl logs --tail=1 --prefix
[pod/web-689b9bdbdd-bx5qr/nginx] 2026/12/07 01:40:29 [notice] 1#1: start worker process 37
[pod/web-689b9bdbdd-l7hfp/nginx] 2026/12/07 01:40:29 [notice] 1#1: start worker process 36
[pod/web-689b9bdbdd-s5rlg/nginx] 2026/12/07 01:40:29 [notice] 1#1: start worker process 35
```

`xargs -n1` は、名前を 1 つずつ、`kubectl logs` に渡す。

## 大きなクラスターで使うとき

`jq` に渡す JSON は大きいことがある。`kubectl get pods -A -o json` は、全名前空間の全 Pod の全フィールドを返すので、大きなクラスターでは、時間がかかり、出力も大きくなる。対象の名前空間や、ラベルを、先に `kubectl` の側で絞っておく。

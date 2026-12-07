# Kubernetes とはなにか

`docker run` でコンテナを一つ動かすだけなら、マシンは一台あれば足りる。困りはじめるのは、同じアプリケーションを三つ並べたくなったときや、動かしているマシンが止まったとき、止めずに新しいバージョンへ入れ替えたいときである。マシンが十台に増えれば、どのコンテナがどのマシンで動いているのかを、人間が覚えておくことにもなる。

Kubernetes は複数のマシンにまたがってコンテナを動かし、あらかじめ書いた状態に保ち続けるコンテナオーケストレーションシステムである。コンテナを動かす場所を決め、止まったものは起動し直し、数を増やしたり減らしたりする。コンテナイメージを作る仕組みは含まない。Docker や BuildKit で作ったイメージをレジストリに置いておくと、Kubernetes がそこから取得して動かす。

Google が 2014 年にオープンソースにし、現在は Cloud Native Computing Foundation（CNCF）がホストしている。開発は <https://github.com/kubernetes/kubernetes> で行われている。Go で書かれていて、ライセンスは Apache License 2.0 である。名前はギリシャ語で操舵手を意味する語に由来し、K と s のあいだに 8 文字あることから K8s とも略される。

## 操作を命じず、状態を宣言する

Kubernetes の使い方の中心は、操作を命じることではなく、状態を書くことにある。「nginx のコンテナを 3 つ動かしておく」と書いて渡すと、Kubernetes は現在の状態を調べ、足りなければ起動し、多ければ止める。この、書いて渡した状態を望ましい状態と呼ぶ。

![利用者が書いた望ましい状態と現在の状態を、コントローラーが見比べて差を埋める](../images/reconcile.svg)

望ましい状態は Kubernetes の API サーバーに保存される。これとは別に、コントローラーという部品が、保存された望ましい状態と現在の状態を見比べつづけている。差があれば、差を埋める操作をする。この繰り返しを調整ループと呼ぶ。一度きりの命令なら、実行したあとに状態が崩れても放置される。調整ループは繰り返し動くので、崩れた状態も元に戻される。

実際に確かめてみよう。nginx のコンテナを 3 つ動かす Deployment を作り、動いている Pod を一つ消す。Pod は、Kubernetes がコンテナを動かす単位で、Deployment は Pod の数と中身を宣言するものである。クラスターの作り方は[「k3s でクラスターを立てる」](k3s.md)で説明するので、ここでは結果だけを読めばよい。

```console
$ kubectl create deployment hello --image=nginx:1.29 --replicas=3
deployment.apps/hello created
$ kubectl get pods
NAME                     READY   STATUS    RESTARTS   AGE
hello-6c444d6966-8nswp   1/1     Running   0          0s
hello-6c444d6966-rmhvm   1/1     Running   0          0s
hello-6c444d6966-zwgtb   1/1     Running   0          0s
$ kubectl delete pod/hello-6c444d6966-8nswp
pod "hello-6c444d6966-8nswp" deleted from default namespace
$ kubectl get pods
NAME                     READY   STATUS    RESTARTS   AGE
hello-6c444d6966-gj27s   1/1     Running   0          2s
hello-6c444d6966-rmhvm   1/1     Running   0          2s
hello-6c444d6966-zwgtb   1/1     Running   0          2s
$ kubectl delete deployment hello
deployment.apps "hello" deleted from default namespace
```

`kubectl delete` を実行した人間は、そのあとに何もしていない。それでも Pod は 3 つに戻っている。消した Pod の名前は一覧になく、AGE の短い Pod が調整ループによって作り直された Pod である。

## 最初に覚える言葉

この本の前半で、次の五つの言葉が繰り返し出てくる。

| 言葉 | 指すもの |
|---|---|
| クラスター | Kubernetes が管理するマシンの集まり |
| ノード | クラスターに参加している 1 台のマシン。物理でも仮想でもよい |
| Pod | 1 つ以上のコンテナをまとめた、Kubernetes が動かす最小の単位 |
| Deployment | 同じ Pod を何個、どのイメージで動かすかを宣言するもの |
| Service | 複数の Pod に、変わらない名前と IP アドレスで届くようにするもの |

Pod は作り直されるたびに名前も IP アドレスも変わる。そのため、Pod の IP アドレスを直接使わず、Service の名前で呼ぶのが Kubernetes の基本の作法である。Deployment と Service は[「基本的な使い方」](../basics/README.md)の章で実際に作る。

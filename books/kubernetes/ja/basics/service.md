# `kubectl expose`: Service で到達先を固定する

Deployment が動かしている Pod は、作り直されるたびに名前と IP アドレスが変わる。別のアプリケーションから呼びたいとき、Pod の IP アドレスをそのまま書いても、次に Pod が入れ替わったときに届かなくなる。

## Service を作る

Service は、同じ役割の Pod の手前に置く、名前と IP アドレスが変わらない窓口である。まず、呼ばれる側の Deployment を用意する。

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=2
deployment.apps/web created
$ kubectl expose deployment web --port=80
service/web exposed
$ kubectl get service web
NAME   TYPE        CLUSTER-IP      EXTERNAL-IP   PORT(S)   AGE
web    ClusterIP   10.43.136.203   <none>        80/TCP    0s
```

`kubectl expose` は Deployment の Pod を選ぶ条件を引き継いだ Service を作る。`--port` は Service が待ち受けるポートである。`TYPE` の `ClusterIP` はクラスターの中でだけ使える IP アドレスを Service に割り当てるという意味で、`--type` を付けなければこの種類になる。`CLUSTER-IP` の値が Service の IP アドレスである。

## Service の名前で呼ぶ

Service には IP アドレスに加えて、クラスターの DNS に登録される名前が付く。同じ名前空間の Pod からは Service の名前（`web`）だけで呼べる。

使い捨ての Pod から、`curl` で Service を呼んでみる。`-s` は進捗の表示を止め、`-I` は応答のヘッダーだけを取得する。

```console
$ kubectl run client --rm -i --restart=Never --image=curlimages/curl -- curl -sI http://web
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:08:40 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes

All commands and output from this session will be recorded in container logs, including credentials and sensitive information passed through the command prompt.
If you don't see a command prompt, try pressing enter.
pod "client" deleted from default namespace
```

`HTTP/1.1 200 OK` が返ってきたので、Service の名前で nginx に届いた。最後の 3 行は[「`kubectl run`: Pod を動かす」](pod.md)で見た `kubectl run --rm -i` の案内（2 行）と、Pod を削除した表示である。DNS 名の詳しい仕組みは[「Service の DNS 名」](../network/dns.md)で説明する。

## Service がどの Pod に届けるか

Service はリソースの一つとして、届け先の Pod を選ぶ条件（セレクター）を持つ。セレクターは Pod に付けたラベルに一致する。

```console
$ kubectl get service web -o wide
NAME   TYPE        CLUSTER-IP      EXTERNAL-IP   PORT(S)   AGE   SELECTOR
web    ClusterIP   10.43.136.203   <none>        80/TCP    3s    app=web
```

`SELECTOR` の列の `app=web` が条件である。`kubectl create deployment` は Pod に `app=web` のラベルを付けていて、`kubectl expose` はそれをセレクターに写した。届け先になっている Pod の IP アドレスは、EndpointSlice というリソースに記録される。

```console
$ kubectl get endpointslices
NAME         ADDRESSTYPE   PORTS   ENDPOINTS               AGE
kubernetes   IPv4          6443    192.168.100.11          2m25s
web-xfcw4    IPv4          80      10.42.0.25,10.42.0.26   3s
$ kubectl get pods -o wide
NAME                   READY   STATUS    RESTARTS   AGE   IP           NODE    NOMINATED NODE   READINESS GATES
web-689b9bdbdd-8nvv4   1/1     Running   0          4s    10.42.0.25   node1   <none>           <none>
web-689b9bdbdd-v7wwm   1/1     Running   0          4s    10.42.0.26   node1   <none>           <none>
```

EndpointSlice の `ENDPOINTS` と、Pod の `IP` が一致している。Pod の数を変えると、EndpointSlice の中身も追従する。

```console
$ kubectl scale deployment web --replicas=3
deployment.apps/web scaled
$ kubectl get endpointslices
NAME         ADDRESSTYPE   PORTS   ENDPOINTS                          AGE
kubernetes   IPv4          6443    192.168.100.11                     2m26s
web-xfcw4    IPv4          80      10.42.0.25,10.42.0.26,10.42.0.28   4s
```

ラベルとセレクターの仕組みは[「ラベルとセレクター」](../manifest/labels.md)で、Service の種類と DNS 名は[「Service とネットワーク」](../network/README.md)の章で説明する。

## 片付ける

この章で作ったものを消す。Service は Deployment とは別のリソースなので、別々に消す。

```console
$ kubectl delete service web
service "web" deleted from default namespace
$ kubectl delete deployment web
deployment.apps "web" deleted from default namespace
```

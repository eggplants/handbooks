# NodePort と LoadBalancer

ClusterIP の Service は、クラスターの外からは使えない。ブラウザーや、クラスターの外のシステムから、Pod で動くアプリケーションを呼びたい。ノードの IP アドレスは Pod の IP アドレスと違い、クラスターの外から届く。この性質を使うのが、NodePort と LoadBalancer である。

この節の例は `node1`（192.168.100.11）と `node2`（192.168.100.12）の 2 ノードのクラスターで動かしている。

## NodePort: ノードのポートで受ける

`type: NodePort` の Service はすべてのノードの、同じポートを開き、届いた通信を Service の届け先に転送する。ポートの番号は既定では 30000 から 32767 の範囲から、自動で割り当てられる。

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web-np
spec:
  type: NodePort
  selector:
    app: web
  ports:
    - port: 80
      targetPort: 80
      nodePort: 30080
```

`nodePort` を書くと、番号を固定できる。書かなければ、割り当てられる。

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=2
deployment.apps/web created
$ kubectl apply -f web-np.yaml
service/web-np created
$ kubectl get service web-np
NAME     TYPE       CLUSTER-IP    EXTERNAL-IP   PORT(S)        AGE
web-np   NodePort   10.43.26.83   <none>        80:30080/TCP   0s
```

`PORT(S)` の `80:30080/TCP` は、Service のポート 80 が各ノードの 30080 番ポートで受けられることを表す。どのノードの IP アドレスを指定しても届く。Pod がいないノードに届いた通信も、Pod のいるノードに転送される。どのノードの IP アドレスでも届くことを、`curl` を入れた Pod から、2 つのノードに送って確かめる。

```console
$ kubectl run client --image=curlimages/curl -- sleep 3600
pod/client created
$ kubectl exec client -- curl -sI http://192.168.100.11:30080
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:23:16 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes
$ kubectl exec client -- curl -sI http://192.168.100.12:30080
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:23:16 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes
```

どちらも `HTTP/1.1 200 OK` が返る。クラスターの外から使うときは、ノードのファイアウォールで、このポートを開ける必要がある。NodePort は、ポートが 30000 番台に限られ、ノードの IP アドレスを知っていなければならないので、本番で、利用者に直接見せる窓口には向かない。

## LoadBalancer: 外部の窓口を作る

`type: LoadBalancer` の Service はクラスターの外に置いたロードバランサーに、通信を受けさせる。クラウドのマネージドな Kubernetes では、Service を作ると、クラウドのロードバランサーが自動で作られ、`EXTERNAL-IP` に、その IP アドレスが入る。

ロードバランサーのない環境では、LoadBalancer の Service は、`EXTERNAL-IP` が `<pending>` のまま残る。k3s は ServiceLB という、ロードバランサーの代わりをする仕組みを持っていて、LoadBalancer の Service が動く。

```console
$ kubectl expose deployment web --name=web-lb --type=LoadBalancer --port=8000 --target-port=80
service/web-lb exposed
$ kubectl get service web-lb
NAME     TYPE           CLUSTER-IP    EXTERNAL-IP                     PORT(S)          AGE
web-lb   LoadBalancer   10.43.9.128   192.168.100.11,192.168.100.12   8000:32239/TCP   6s
```

`EXTERNAL-IP` に、2 つのノードの IP アドレスが入った。ServiceLB は LoadBalancer の Service ごとに、`kube-system` 名前空間に DaemonSet を作り、すべてのノードで、Service のポートを待ち受ける Pod を動かす。

```console
$ kubectl get daemonset --namespace kube-system
NAME                     DESIRED   CURRENT   READY   UP-TO-DATE   AVAILABLE   NODE SELECTOR   AGE
svclb-traefik-0468dc76   2         2         2       2            2           <none>          16m
svclb-web-lb-08a0f343    2         2         2       2            2           <none>          6s
```

`svclb-web-lb-…` が、`web-lb` のための DaemonSet である。`svclb-traefik-…` は、Ingress のために最初からある、Traefik の分である。ServiceLB の Pod は、ノードのポートを占有するので、同じポートを使う LoadBalancer の Service は、ひとつのクラスターに 2 つ作れない。Traefik が 80 番と 443 番を使っているので、これらのポートはほかの Service で使えない。この例で 8000 番を選んだのは、そのためである。

```console
$ kubectl exec client -- curl -sI http://192.168.100.12:8000
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:23:22 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes
```

`EXTERNAL-IP` の IP アドレスに、Service のポートで届く。Service ごとにロードバランサーを作りたくないときは、`ClusterIP` のまま、[「Ingress: HTTP で外に公開する」](ingress.md)の Ingress で、入口を 1 か所にまとめる。

# Ingress: HTTP で外に公開する

Web アプリケーションが 10 個あるとき、それぞれに LoadBalancer の Service を作ると、ロードバランサーと IP アドレスが 10 個要る。ホスト名やパスで振り分けるなら、HTTP のリクエストを 1 か所で受けて、振り分ければ足りる。Ingress はその振り分けの規則を書くリソースである。

## Ingress と Ingress コントローラー

Ingress は規則を書くだけで、通信を受けて振り分ける仕事はしない。それをするのが Ingress コントローラーである。コントローラーは Ingress の規則を読んで、自分の設定に変える。k3s は Ingress コントローラーとして Traefik を最初から入れている。

```console
$ kubectl get ingressclass
NAME                CONTROLLER                      PARAMETERS   AGE
traefik (default)   traefik.io/ingress-controller   <none>       60m
$ kubectl get service traefik --namespace kube-system
NAME      TYPE           CLUSTER-IP      EXTERNAL-IP      PORT(S)                      AGE
traefik   LoadBalancer   10.43.183.111   192.168.100.11   80:30952/TCP,443:31111/TCP   60m
```

Ingress は、どのコントローラーが扱うかを、`ingressClassName` で指定する。IngressClass の `traefik` には `(default)` が付いているので、省略すれば Traefik が扱う。Traefik の Service は LoadBalancer で、ノードの 80 番と 443 番のポートで待ち受ける。

## ホスト名で振り分ける

`web.example.com` へのリクエストを、`web` の Service に届ける Ingress を作る。

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web
spec:
  ingressClassName: traefik
  rules:
    - host: web.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: web
                port:
                  number: 80
```

| キー | 意味 |
|---|---|
| `host` | 振り分ける対象のホスト名。省略すると、すべてのホスト名 |
| `path` と `pathType` | パスの条件。`Prefix` は前方一致、`Exact` は完全一致 |
| `backend.service` | 届け先の Service の名前とポート |

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=2
deployment.apps/web created
$ kubectl expose deployment web --port=80
service/web exposed
$ kubectl apply -f web-ingress.yaml
ingress.networking.k8s.io/web created
$ kubectl get ingress
NAME   CLASS     HOSTS             ADDRESS          PORTS   AGE
web    traefik   web.example.com   192.168.100.11   80      3s
```

`ADDRESS` に、Traefik が受けているノードの IP アドレスが入る。Traefik はリクエストの `Host` ヘッダーを見て、規則に合うものだけを、届け先に送る。`Host` ヘッダーに規則のホスト名を付けて、Traefik に送ってみる。クラスターの中の Pod から、Traefik の Service を呼ぶ。

```console
$ kubectl run client --image=curlimages/curl -- sleep 3600
pod/client created
$ kubectl exec client -- curl -sI -H 'Host: web.example.com' http://traefik.kube-system
HTTP/1.1 200 OK
Accept-Ranges: bytes
Content-Length: 896
Content-Type: text/html
Date: Mon, 07 Dec 2026 02:07:36 GMT
Etag: "69d4ec68-380"
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Server: nginx/1.29.8
$ kubectl exec client -- curl -s -H 'Host: other.example.com' http://traefik.kube-system
404 page not found
```

規則に合う `web.example.com` は nginx に届いて、200 が返る。合わない `other.example.com` は Traefik が `404 page not found` を返す。クラスターの外からは DNS で `web.example.com` を、ノードの IP アドレスに向けると、同じように届く。

## パスで振り分ける

1 つのホスト名の下で、パスごとに別の Service に振り分けられる。`/api/` を `api` の Service に、それ以外を `web` の Service に届ける。`api` の Pod は `/api/` のパスに、別の内容を返すようにしておく。

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: multi
spec:
  rules:
    - host: shop.example.com
      http:
        paths:
          - path: /api/
            pathType: Prefix
            backend:
              service:
                name: api
                port:
                  number: 80
          - path: /
            pathType: Prefix
            backend:
              service:
                name: web
                port:
                  number: 80
```

```console
$ kubectl create deployment api --image=nginx:1.29
deployment.apps/api created
$ kubectl expose deployment api --port=80
service/api exposed
$ kubectl get pods -l app=web -o name | xargs -I{} kubectl exec {} -- sh -c 'echo "this is web" > /usr/share/nginx/html/index.html'
$ kubectl exec deployment/api -- sh -c 'mkdir -p /usr/share/nginx/html/api && echo "this is api" > /usr/share/nginx/html/api/index.html'
$ kubectl apply -f multi-ingress.yaml
ingress.networking.k8s.io/multi created
$ kubectl exec client -- curl -s -H 'Host: shop.example.com' http://traefik.kube-system/api/
this is api
$ kubectl exec client -- curl -s -H 'Host: shop.example.com' http://traefik.kube-system/
this is web
```

`/api/` へのリクエストは `api` の Pod に、`/` へのリクエストは `web` の Pod に届いた。パスが複数の規則に合うときは、長いパスが優先される。Traefik は規則に合ったパスを、そのまま届け先に渡す。パスの一部を取り除いて渡す設定は、Ingress コントローラーごとの拡張で、Traefik では Middleware を使う。

## TLS

HTTPS で受けるには、`spec.tls` に、証明書と鍵を入れた Secret の名前と、ホスト名を書く。Secret は[「Secret: 秘密の値を渡す」](../config/secret.md)で説明する。

```yaml
spec:
  tls:
    - hosts:
        - web.example.com
      secretName: web-tls
```

## Gateway API

Ingress の次に作られた仕様に、Gateway API がある。通信の入口（Gateway）と、振り分けの規則（HTTPRoute など）を別のリソースに分けて、役割の違う人が別々に管理できるようにしている。k3s は Gateway API の CRD（CustomResourceDefinition。リソースの種類を足す仕組み）を最初から入れている。

```console
$ kubectl get crd | grep gateway.networking.k8s.io | head -n 3
backendtlspolicies.gateway.networking.k8s.io   Namespaced   v1(storage)           2026-12-07T01:06:35Z
gatewayclasses.gateway.networking.k8s.io       Cluster      v1(storage),v1beta1   2026-12-07T01:06:35Z
gateways.gateway.networking.k8s.io             Namespaced   v1(storage),v1beta1   2026-12-07T01:06:35Z
$ kubectl get gatewayclass
No resources found
```

CRD はあるが、GatewayClass はない。Gateway API を使うには、Gateway API に対応したコントローラーを有効にして、GatewayClass を作る。k3s の Traefik は Gateway API に対応しているが、既定では無効である。

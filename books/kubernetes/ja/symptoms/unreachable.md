# Service に届かない

Pod は `Running` で、`READY` も `1/1` である。それでも、Service の名前で呼ぶと、応答がない。Pod と Service のどちらにも見た目の異常がないとき、Service と Pod のつなぎ目を調べる。次の 5 点を確かめる。

1. Pod が `Ready` か
2. Service の届け先（EndpointSlice）に、Pod の IP アドレスが入っているか
3. Service の `targetPort` がコンテナの待ち受けるポートと一致しているか
4. DNS で名前が引けるか（[「Service の DNS 名」](../network/dns.md)）
5. NetworkPolicy が通信を止めていないか（[「NetworkPolicy: Pod 同士の通信を絞る」](../network/policy.md)）

## EndpointSlice が空のとき

Service は `selector` に合う、`Ready` の Pod だけを、届け先にする。届け先が見つからないと、Service の通信は、どこにも届かない。`selector` に、タイプミスがある Service を作る。

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  selector:
    app: wbe
  ports:
    - port: 80
      targetPort: 80
```

```console
$ kubectl create deployment web --image=nginx:1.29
deployment.apps/web created
$ kubectl apply -f web-svc.yaml
service/web created
$ kubectl run client --image=curlimages/curl -- sleep 3600
pod/client created
$ kubectl exec client -- curl -sS -m 3 http://web
curl: (28) Connection timed out after 3001 milliseconds
command terminated with exit code 28
```

応答がなく、3 秒でタイムアウトした。EndpointSlice を見ると、届け先が空である。

```console
$ kubectl get endpointslices -l kubernetes.io/service-name=web
NAME        ADDRESSTYPE   PORTS     ENDPOINTS   AGE
web-xj69r   IPv4          <unset>   <unset>     5s
$ kubectl describe service web | grep -E 'Selector|Endpoints'
Selector:                 app=wbe
Endpoints:
```

`ENDPOINTS` が `<unset>` なのは、届け先がいないからである。Service の `Selector` が `app=wbe` で、Pod のラベルは `app=web` である。Pod のラベルと、Service の `selector` を見比べる。

```console
$ kubectl get pods --show-labels
NAME                   READY   STATUS    RESTARTS   AGE   LABELS
client                 1/1     Running   0          5s    run=client
web-689b9bdbdd-jbncj   1/1     Running   0          5s    app=web,pod-template-hash=689b9bdbdd
$ kubectl patch service web -p '{"spec":{"selector":{"app":"web"}}}'
service/web patched
$ kubectl get endpointslices -l kubernetes.io/service-name=web
NAME        ADDRESSTYPE   PORTS   ENDPOINTS     AGE
web-xj69r   IPv4          80      10.42.0.163   9s
$ kubectl exec client -- curl -sI -m 3 http://web
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:33:12 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes
```

`selector` を直すと、EndpointSlice に Pod の IP アドレスが入り、通信が届いた。Pod が `Ready` でないときは、EndpointSlice には IP アドレスが残るが、`ready` が `false` になり、通信は届けられない。`kubectl describe service` の `Endpoints` には、`Ready` の Pod だけが出る。

## `targetPort` が違うとき

EndpointSlice に Pod が入っていても、`targetPort` が、コンテナが待ち受けるポートと違っていれば、通信は届かない。`targetPort` を 8080 にした Service に変える。nginx は 80 番で待ち受けている。

```console
$ kubectl patch service web -p '{"spec":{"ports":[{"port":80,"targetPort":8080}]}}'
service/web patched
$ kubectl get endpointslices -l kubernetes.io/service-name=web
NAME        ADDRESSTYPE   PORTS   ENDPOINTS     AGE
web-xj69r   IPv4          8080    10.42.0.163   14s
$ kubectl exec client -- curl -sS -m 3 http://web
curl: (7) Failed to connect to web:80 after 0 ms: Could not connect to server
command terminated with exit code 7
```

EndpointSlice には、Pod の IP アドレスが入っているが、ポートが `8080` で、Pod の中でそのポートを待ち受けているものがない。Service が見ているポートと、コンテナが実際に待ち受けているポートは、別々に確かめる。Pod の中から、直接呼んでみると、コンテナ側が動いているかが分かる。

```console
$ kubectl exec deployment/web -- curl -sI http://localhost:80
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:33:17 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes
```

`localhost:80` では応答が返る。コンテナは 80 番で待ち受けている。Service の `targetPort` を 80 に合わせるか、コンテナの待ち受けを 8080 に変えるかのどちらかで、両者は揃う。ここでは、コンテナを変えずに、Service を直す。

```console
$ kubectl patch service web -p '{"spec":{"ports":[{"port":80,"targetPort":80}]}}'
service/web patched
$ kubectl exec client -- curl -sI -m 3 http://web
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:33:22 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes
```

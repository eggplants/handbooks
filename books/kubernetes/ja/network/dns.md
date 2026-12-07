# Service の DNS 名

Service を作り直すと、その IP アドレス（ClusterIP）は別の値になる。アプリケーションの設定には IP アドレスではなく名前を書きたい。Kubernetes のクラスターには、DNS サーバーが入っていて、Service を作ると、その名前が自動で登録される。k3s では、CoreDNS がこの役目を担っている。

## DNS 名の形

Service の DNS 名は `Service の名前.名前空間.svc.cluster.local` の形である。`web` という Service を `default` 名前空間に作ると、`web.default.svc.cluster.local` で引ける。

同じ名前空間の Pod からは `web` だけで足りる。別の名前空間からは `web.dev` のように、名前空間までを付ける。この短い名前が引けるのは、Pod の `/etc/resolv.conf` に、DNS サーバーと、検索ドメインが書かれているためである。確かめるために、`curl` を入れた Pod を動かしておく。

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=2
deployment.apps/web created
$ kubectl expose deployment web --port=8080 --target-port=80
service/web exposed
$ kubectl run client --image=curlimages/curl -- sleep 3600
pod/client created
$ kubectl exec client -- cat /etc/resolv.conf
search default.svc.cluster.local svc.cluster.local cluster.local
nameserver 10.43.0.10
options ndots:5
```

`nameserver` は、クラスターの DNS（CoreDNS）の IP アドレスで、`kube-system` 名前空間の `kube-dns` という Service の `CLUSTER-IP` である。

```console
$ kubectl get service kube-dns --namespace kube-system
NAME       TYPE        CLUSTER-IP   EXTERNAL-IP   PORT(S)                  AGE
kube-dns   ClusterIP   10.43.0.10   <none>        53/UDP,53/TCP,9153/TCP   15m
```

`search` の 3 つが、検索ドメインである。`web` のように、ドット（`.`）を含まない名前を引くとき、リゾルバーは検索ドメインを順に付けて試す。`web.default.svc.cluster.local` が見つかった時点で、答えが返る。`options ndots:5` は、名前に含まれるドットの数が 5 つより少ないとき、検索ドメインを付けた名前を先に引くという設定である。

名前を、検索ドメインなしで引くには、末尾にドットを付けて、完全な形で書く。`nslookup` で、Service の名前を引くと、ClusterIP が返る。

```console
$ kubectl exec client -- nslookup web.default.svc.cluster.local.
Server:		10.43.0.10
Address:	10.43.0.10:53


Name:	web.default.svc.cluster.local
Address: 10.43.7.113
$ kubectl get service web
NAME   TYPE        CLUSTER-IP    EXTERNAL-IP   PORT(S)    AGE
web    ClusterIP   10.43.7.113   <none>        8080/TCP   2s
```

`Address` が、`web` の ClusterIP と一致している。

`ndots:5` のために、`example.com` のようなクラスターの外の名前も、ドットが 1 つしかないので、まず検索ドメインを付けた名前を順に引き、すべて失敗してから、本来の名前を引く。外部の名前を頻繁に引くアプリケーションでは、この余分な問い合わせが遅さの原因になりうる。名前の末尾にドットを付けると（`example.com.`）、検索ドメインを付けずに引く。

## ヘッドレス Service: Pod の IP アドレスを返す

`spec.clusterIP: None` の Service を、ヘッドレス Service と呼ぶ。ClusterIP を持たず、名前を引くと、ClusterIP の代わりに、届け先の Pod の IP アドレスを、すべて返す。クライアントが Pod を自分で選ぶ必要があるときや、StatefulSet の Pod を個別に呼ぶときに使う。

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web-headless
spec:
  clusterIP: None
  selector:
    app: web
  ports:
    - port: 80
```

```console
$ kubectl apply -f headless.yaml
service/web-headless created
$ kubectl exec client -- nslookup web-headless.default.svc.cluster.local.
Server:		10.43.0.10
Address:	10.43.0.10:53


Name:	web-headless.default.svc.cluster.local
Address: 10.42.0.130
Name:	web-headless.default.svc.cluster.local
Address: 10.42.0.129
$ kubectl get pods -l app=web -o wide
NAME                   READY   STATUS    RESTARTS   AGE   IP            NODE    NOMINATED NODE   READINESS GATES
web-689b9bdbdd-4l26m   1/1     Running   0          2s    10.42.0.129   node1   <none>           <none>
web-689b9bdbdd-8n66p   1/1     Running   0          2s    10.42.0.130   node1   <none>           <none>
```

`nslookup` が、Pod 2 つの IP アドレスを返している。ClusterIP のある Service は、1 つの IP アドレスを返す。ヘッドレス Service と StatefulSet の組み合わせは、[「StatefulSet: 名前とストレージを保つ」](../workloads/statefulset.md)で使った。

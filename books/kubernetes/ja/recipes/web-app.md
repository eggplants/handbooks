# Web アプリを公開する

nginx で作った小さな Web サイトを、クラスターに置いて、`shop.example.com` というホスト名で、HTTP で見られるようにしたい。ここまでに出てきた部品を、順に組み合わせる。ページの内容を ConfigMap に入れ、Deployment で動かし、Service と Ingress で公開する。

## マニフェストを書く

1 つのファイルに、`---` で区切って、必要なリソースを全部書く。

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: shop
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: shop-content
  namespace: shop
data:
  index.html: |
    <h1>Welcome to the shop</h1>
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: shop
  namespace: shop
spec:
  replicas: 2
  selector:
    matchLabels:
      app: shop
  template:
    metadata:
      labels:
        app: shop
    spec:
      containers:
        - name: nginx
          image: nginx:1.29
          ports:
            - containerPort: 80
          readinessProbe:
            httpGet:
              path: /
              port: 80
          resources:
            requests:
              cpu: 50m
              memory: 32Mi
            limits:
              memory: 64Mi
          volumeMounts:
            - name: content
              mountPath: /usr/share/nginx/html
      volumes:
        - name: content
          configMap:
            name: shop-content
---
apiVersion: v1
kind: Service
metadata:
  name: shop
  namespace: shop
spec:
  selector:
    app: shop
  ports:
    - port: 80
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: shop
  namespace: shop
spec:
  rules:
    - host: shop.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: shop
                port:
                  number: 80
```

| リソース | 役割 |
|---|---|
| Namespace | 関連するものを、名前空間でまとめる（[「名前空間」](../manifest/namespaces.md)） |
| ConfigMap | 公開するページの中身（[「ConfigMap: 設定を Pod の外に置く」](../config/configmap.md)） |
| Deployment | nginx の Pod を 2 つ動かす。`readinessProbe` で、準備ができた Pod だけを届け先にする（[「`startupProbe` / `readinessProbe` / `livenessProbe`: 起動と準備の完了を伝える」](../workloads/probes.md)）。`resources` で、CPU とメモリの要求量（`requests`）と、メモリの上限（`limits`）を決める |
| Service | Pod の手前の窓口（[「Service とネットワーク」](../network/README.md)） |
| Ingress | ホスト名で、Service に振り分ける（[「Ingress: HTTP で外に公開する」](../network/ingress.md)） |

## 反映する

```console
$ kubectl apply -f shop.yaml
namespace/shop created
configmap/shop-content created
deployment.apps/shop created
service/shop created
ingress.networking.k8s.io/shop created
$ kubectl get all,ingress,configmap --namespace shop
NAME                      READY   STATUS    RESTARTS   AGE
pod/shop-696bcf5f-58rgw   1/1     Running   0          1s
pod/shop-696bcf5f-txp7m   1/1     Running   0          1s

NAME           TYPE        CLUSTER-IP     EXTERNAL-IP   PORT(S)   AGE
service/shop   ClusterIP   10.43.160.62   <none>        80/TCP    1s

NAME                   READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/shop   2/2     2            2           1s

NAME                            DESIRED   CURRENT   READY   AGE
replicaset.apps/shop-696bcf5f   2         2         2       1s

NAME                             CLASS     HOSTS              ADDRESS          PORTS   AGE
ingress.networking.k8s.io/shop   traefik   shop.example.com   192.168.100.11   80      1s

NAME                         DATA   AGE
configmap/kube-root-ca.crt   1      1s
configmap/shop-content       1      1s
```

## 確かめる

`shop.example.com` は、名前を引けないホスト名なので、Traefik の Service（`traefik.kube-system`）に、`Host` ヘッダーを付けて送る。Ingress の `host` に合えば、`shop` の Service に届く。クラスターの中の Pod から送る。

```console
$ kubectl run client --image=curlimages/curl -- sleep 3600
pod/client created
$ kubectl exec client -- curl -s -H 'Host: shop.example.com' http://traefik.kube-system
<h1>Welcome to the shop</h1>
```

ConfigMap に書いた HTML が返った。

## 更新する

ページの内容を変える。ConfigMap を書き換えて反映すると、マウントされたファイルは、しばらくして新しくなる。すぐに確かめたいときは、Deployment を再起動する。

```console
$ sed -i 's/Welcome to the shop/Welcome to the new shop/' shop.yaml
$ kubectl diff -f shop.yaml | grep '^[-+] '
-    <h1>Welcome to the shop</h1>
+    <h1>Welcome to the new shop</h1>
$ kubectl apply -f shop.yaml
namespace/shop unchanged
configmap/shop-content configured
deployment.apps/shop unchanged
service/shop unchanged
ingress.networking.k8s.io/shop unchanged
$ kubectl rollout restart deployment/shop --namespace shop
deployment.apps/shop restarted
$ kubectl exec client -- curl -s -H 'Host: shop.example.com' http://traefik.kube-system
<h1>Welcome to the new shop</h1>
```

`kubectl diff` で、変わる部分だけが出た。`kubectl rollout restart` で、Pod が入れ替わる。入れ替えが終わるのを待ってから確かめると、新しい内容が返った。

## 片付ける

マニフェストで作ったものは、同じマニフェストで消せる。

```console
$ kubectl delete -f shop.yaml
namespace "shop" deleted
configmap "shop-content" deleted from shop namespace
deployment.apps "shop" deleted from shop namespace
service "shop" deleted from shop namespace
ingress.networking.k8s.io "shop" deleted from shop namespace
```

# NetworkPolicy: Pod 同士の通信を絞る

既定ではクラスターの中のどの Pod からもほかのすべての Pod に届く。データベースの Pod にはアプリケーションの Pod からだけ届けばよい。誰でも届く状態を絞るのが、NetworkPolicy である。

## 既定では、すべて通る

`web` の Pod と、通信を送る 2 つの Pod を作る。`allowed` には、`role=client` のラベルを付ける。`denied` には、付けない。

```console
$ kubectl create deployment web --image=nginx:1.29
deployment.apps/web created
$ kubectl expose deployment web --port=80
service/web exposed
$ kubectl run allowed --image=curlimages/curl --labels=role=client -- sleep 3600
pod/allowed created
$ kubectl run denied --image=curlimages/curl -- sleep 3600
pod/denied created
$ kubectl exec allowed -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://web
200
$ kubectl exec denied -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://web
200
```

`-m 3` は、3 秒で諦める指定である。どちらからも 200 が返る。

## 許可する相手を書く

NetworkPolicy は `podSelector` で守る Pod を選び、`ingress` に、受けてよい通信を書く。ある Pod が NetworkPolicy の対象になると、書かれていない通信は、受けられなくなる。次の NetworkPolicy は、`app=web` の Pod が `role=client` のラベルを持つ Pod からだけ、80 番ポートの通信を受ける。

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: web-allow-client
spec:
  podSelector:
    matchLabels:
      app: web
  policyTypes:
    - Ingress
  ingress:
    - from:
        - podSelector:
            matchLabels:
              role: client
      ports:
        - protocol: TCP
          port: 80
```

```console
$ kubectl apply -f allow-client.yaml
networkpolicy.networking.k8s.io/web-allow-client created
$ kubectl exec allowed -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://web
200
$ kubectl exec denied -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://web
curl: (7) Failed to connect to web:80 after 0 ms: Could not connect to server
000
command terminated with exit code 7
```

`allowed` は、これまでどおり届く。`denied` は、接続を断られた。

NetworkPolicy の `ports` に書くのは、届け先の Pod のポート（Service の `targetPort`）である。通信は Service の IP アドレスとポートから、Pod の IP アドレスとポートに書き換えられたあとで、NetworkPolicy の規則に照らされるので、Service の `port` は使われない。

`from` には `podSelector` のほかに、`namespaceSelector`（名前空間で選ぶ）と、`ipBlock`（IP アドレスの範囲で選ぶ）を書ける。`policyTypes` に `Egress` を足すと、Pod から出る通信も絞れる。出る通信を絞ると、DNS の問い合わせも止まるので、DNS サーバーへの通信は許可に加える。

## ネットワークプラグインが対応していないと、NetworkPolicy は適用されない

NetworkPolicy はクラスターに規則を保存するだけである。通信を実際に止めるのは、ネットワークプラグインの仕事である。プラグインが NetworkPolicy に対応していないと、NetworkPolicy を作っても、何も起きない。k3s は Pod のネットワークに flannel を使っているが、flannel だけでは NetworkPolicy を適用できない。そこで、k3s は kube-router の NetworkPolicy コントローラーを組み込んでいる。

## すべての通信を止める

`podSelector: {}` は、名前空間のすべての Pod を選ぶ。`ingress` を書かなければ、何も許可しないので、名前空間の Pod に届く通信を、すべて止められる。ここから、必要な通信だけを許可していくのが、安全な作り方である。

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
spec:
  podSelector: {}
  policyTypes:
    - Ingress
```

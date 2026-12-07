# Service とネットワーク

Pod は、作り直されるたびに IP アドレスが変わる。Service は、Pod の手前に置く、名前と IP アドレスが変わらない窓口である。Service に届いた通信は、セレクターに合う Pod のどれかに振り分けられる。

Kubernetes のネットワークには、前提が二つある。一つは、すべての Pod がクラスターの中で固有の IP アドレスを持ち、アドレス変換なしで、ほかのすべての Pod と通信できることである。もう一つは、Pod の IP アドレスの代わりに、Service を窓口として使うことである。

![Service の type が上がるごとに、経路に窓口が加わる](../images/service-types.svg)

Service の `type` は主に三つある（ほかに、外部の DNS 名を返す `ExternalName` がある）。`ClusterIP` はクラスターの中だけから届く、既定の種類である。`NodePort` はすべてのノードの決まったポートに届いた通信を、ClusterIP に転送する。`LoadBalancer` は NodePort に加えて、クラスターの外にあるロードバランサーから届くようにする。`NodePort` は `ClusterIP` の機能を含み、`LoadBalancer` は `NodePort` の機能を含む。

## Service のマニフェスト

Service は `selector` で届け先の Pod を選び、`ports` で、受け付けるポートと、Pod のポートの対応を書く。

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  selector:
    app: web
  ports:
    - port: 8080
      targetPort: 80
```

| キー | 意味 |
|---|---|
| `selector` | 届け先の Pod を選ぶラベル |
| `ports[].port` | Service が受け付けるポート |
| `ports[].targetPort` | 届け先の Pod のポート。省略すると `port` と同じになる |
| `ports[].protocol` | `TCP`（既定）、`UDP`、`SCTP` |
| `type` | `ClusterIP`（既定）、`NodePort`、`LoadBalancer`、`ExternalName` |

`port` と `targetPort` が違うと、Service のポートと、アプリケーションのポートを切り離せる。nginx が待ち受ける 80 番ポートを、Service は 8080 番で受ける。

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=2
deployment.apps/web created
$ kubectl apply -f web-svc.yaml
service/web created
$ kubectl describe service web
Name:                     web
Namespace:                default
Labels:                   <none>
Annotations:              <none>
Selector:                 app=web
Type:                     ClusterIP
IP Family Policy:         SingleStack
IP Families:              IPv4
IP:                       10.43.205.58
IPs:                      10.43.205.58
Port:                     <unset>  8080/TCP
TargetPort:               80/TCP
Endpoints:                10.42.0.126:80,10.42.0.127:80
Session Affinity:         None
Internal Traffic Policy:  Cluster
Events:                   <none>
```

`Endpoints` に、届け先の Pod の IP アドレスとポート（`IP:targetPort`）が並ぶ。Pod の数が変わったり、Pod が準備できなくなったりすると、この一覧も追従する。

## ClusterIP は、ping に応えない

ClusterIP はどのネットワークインターフェースにも割り当てられていない、仮想の IP アドレスである。ノードの kube-proxy（k3s では組み込みの kube-proxy）が、ClusterIP 宛ての通信を、Pod の IP アドレスに書き換える規則をノードに入れて、Service を実現している。この規則は、TCP や UDP のポートに対するもので、ICMP の `ping` は、この規則に載らない。

```console
$ kubectl run pinger --rm -i --restart=Never --image=busybox:1.37 -- sh -c 'sleep 2; ping -c 2 -W 1 10.43.205.58'
All commands and output from this session will be recorded in container logs, including credentials and sensitive information passed through the command prompt.
If you don't see a command prompt, try pressing enter.
PING 10.43.205.58 (10.43.205.58): 56 data bytes

--- 10.43.205.58 ping statistics ---
2 packets transmitted, 0 packets received, 100% packet loss
pod "pinger" deleted from default namespace
pod default/pinger terminated (Error)
```

`ping` が通らないことは、Service が壊れている証拠ではない。確かめるときは、`curl` で、Service のポートに HTTP のリクエストを送る。

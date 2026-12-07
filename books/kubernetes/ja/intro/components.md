# クラスターの構成要素

`kubectl create deployment` を打ってから、コンテナが動きはじめるまでのあいだに、クラスターの中では誰が何をしているのか。Kubernetes は一つの大きなプログラムではなく、役割の違う複数のプログラムが組み合わさってできている。コントロールプレーンの部品も、ノードの kubelet も、クラスターの状態は API サーバーを通して読み書きする。この形をつかんでおくと、あとの章で出てくるリソースの動きが読みやすくなる。

![コントロールプレーンの API サーバーを中心に、kubectl と各ノードの kubelet がつながる](../images/components.svg)

クラスターの部品は判断をするコントロールプレーンと、コンテナを実際に動かすノードの二組に分かれる。小さなクラスターでは、1 台のノードが両方を動かす。

## コントロールプレーン

コントロールプレーンはクラスター全体の状態を保存し、どのコンテナをどこで動かすかを判断する部品の集まりである。

| 部品 | 役割 |
|---|---|
| kube-apiserver | クラスターの窓口。`kubectl` や、ほかの部品が、この API サーバーを通して状態を読み書きする。受け取ったリソースを検証して、etcd に保存する |
| etcd | クラスターの状態を保存するデータベース。通常は API サーバーだけが読み書きする |
| kube-scheduler | 動かすノードが決まっていない Pod を見つけ、動かすノードを決める |
| kube-controller-manager | Deployment、Node、Job といった、組み込みのコントローラーをまとめて動かす |

クラウド事業者の上で動かすクラスターには、事業者の API と連携する cloud-controller-manager も加わる。自分のマシンや学習用の環境では、通常は動かさない。

## ノード

ノードには次の三つが動いている。

| 部品 | 役割 |
|---|---|
| kubelet | 自分のノードに割り当てられた Pod を API サーバーから受け取り、コンテナランタイムに起動を頼む。Pod の状態は API サーバーへ報告する |
| kube-proxy | Service に届いた通信を、裏の Pod へ振り分ける設定をノードに入れる |
| コンテナランタイム | コンテナを実際に起動する。containerd や CRI-O などがある |

## 誰が何をしたかを、イベントで読む

Pod が動くまでに、どの部品が何をしたかは、イベントから読み取れる。Deployment を一つ作り、そのイベントを、記録した部品の名前（`reportingComponent`）と、対象のリソースの種類といっしょに並べる。

```console
$ kubectl create deployment web --image=nginx:1.29
deployment.apps/web created
$ kubectl get events --sort-by=.metadata.creationTimestamp \
  -o custom-columns=FROM:.reportingComponent,OBJECT:.involvedObject.kind,REASON:.reason,MESSAGE:.message
FROM                    OBJECT       REASON              MESSAGE
default-scheduler       Pod          Scheduled           Successfully assigned default/web-689b9bdbdd-wvzvw to node1
kubelet                 Pod          Pulled              Container image "nginx:1.29" already present on machine and can be accessed by the pod
kubelet                 Pod          Created             Container created
kubelet                 Pod          Started             Container started
replicaset-controller   ReplicaSet   SuccessfulCreate    Created pod: web-689b9bdbdd-wvzvw
deployment-controller   Deployment   ScalingReplicaSet   Scaled up replica set web-689b9bdbdd from 0 to 1
```

イベントの時刻は秒までしか記録されないので、同じ秒に起きた出来事は、行の順番が実際の順番と前後することがある。行の順番ではなく、FROM と OBJECT の組み合わせから、分担を読む。実際に進む順番は次のとおりである。

1. `deployment-controller` が、Deployment（望ましい状態は Pod が 1 つ）に合わせて ReplicaSet の Pod の数を 0 から 1 に増やした。ReplicaSet は同じ Pod の数を保つリソースで、Deployment が内部で作る。
2. `replicaset-controller` が、足りない Pod を 1 つ作った。この時点の Pod には、動かすノードが決まっていない。
3. `default-scheduler` が、Pod を動かすノードを選んだ。`default-scheduler` は、kube-scheduler が既定で使うスケジューラーの名前である。
4. 選ばれたノードの `kubelet` が必要ならイメージを取得し、コンテナを作って起動した。この出力ではイメージがすでにノードにあったので、取得は起きていない。

イベントを出した部品のうち、`deployment-controller`、`replicaset-controller`、`default-scheduler` はコントロールプレーンの部品で、`kubelet` はノードの部品である。コントロールプレーンは「どのノードで動かすか」を決めて API サーバーに書き込むところまでを担当する。実際にコンテナを起動するのは、書き込みを見つけたノードの `kubelet` である。

## k3s での見え方

この本の実行例は k3s で動かしている。k3s はこれらの部品を一つのプログラムにまとめた Kubernetes のディストリビューションである。`k3s server` という 1 つのプロセスの中に、API サーバー、スケジューラー、コントローラー、kubelet、kube-proxy が入っていて、コンテナランタイムとして containerd を同梱している。etcd の代わりに、既定では SQLite を使う（[「k3s の構成」](../k3s/README.md)）。

そのため、`kube-system` 名前空間を調べても、API サーバーやスケジューラーの Pod は見つからない。見つかるのは、DNS や Ingress といった、クラスターの機能を足すアドオンの Pod である。`helm-install-` で始まる Pod はアドオンを入れ終えた Job の Pod で、`Completed` のまま残る。`RESTARTS` が 0 でないものは入れる途中でやり直したものである。名前空間は[「名前空間」](../manifest/namespaces.md)の節で説明する。

```console
$ kubectl get pods --namespace kube-system
NAME                                      READY   STATUS      RESTARTS      AGE
coredns-577d995dff-88n5h                  1/1     Running     0             40s
helm-install-gateway-api-crd-79wmj        0/1     Completed   0             40s
helm-install-traefik-crd-tlhlp            0/1     Completed   0             40s
helm-install-traefik-xrql7                0/1     Completed   1 (30s ago)   40s
local-path-provisioner-56c6584955-t8ck5   1/1     Running     0             40s
metrics-server-778c4649b4-6zdkj           1/1     Running     0             40s
svclb-traefik-0468dc76-4vt8n              2/2     Running     0             28s
traefik-68df944ff7-lkx5q                  1/1     Running     0             28s
$ kubectl get nodes -o wide
NAME    STATUS   ROLES           AGE   VERSION        INTERNAL-IP      EXTERNAL-IP   OS-IMAGE           KERNEL-VERSION             CONTAINER-RUNTIME
node1   Ready    control-plane   46s   v1.37.2+k3s1   192.168.100.11   <none>        K3s v1.37.2+k3s1   7.3.0-11-generic (amd64)   containerd://2.3.7-k3s1
$ kubectl delete deployment web
deployment.apps "web" deleted from default namespace
```

`CONTAINER-RUNTIME` の列に、ノードのコンテナランタイムが出る。k3s では containerd である。k3s の構成は[「k3s の構成」](../k3s/README.md)の章で詳しく説明する。

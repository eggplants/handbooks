# スケジューリングとスケーリング

Deployment で Pod を 6 つ動かすと、6 つの Pod は、どのノードに置かれるのか。Pod を置くノードを決めるのは、コントロールプレーンの kube-scheduler である。スケジューラーは、動かすノードが決まっていない Pod を見つけるたびに、二つの段階で、置き先を選ぶ。

![ノードを条件で絞り込み、残ったノードに点数を付けて、いちばん高いノードに Pod を置く](../images/scheduling-steps.svg)

最初の段階は置けないノードを除くフィルタリングである。`requests` を満たす空きがないノードや、`nodeSelector` に合わないノード、Pod が許可していないテイントの付いたノードが除かれる。残ったノードには、次の段階で点数が付く。Pod を特定のノードに偏らせない、イメージがすでにあるノードを優先する、といった基準で点数が付き、いちばん高いノードに Pod が置かれる。

何も指定しなければ、Pod はほぼ均等にノードに分かれる。この章の例は `node1` と `node2` の 2 ノードのクラスターで動かしている。ただし、[「`kubectl autoscale`: 負荷に応じて Pod を増やす」](autoscale.md)は 1 ノードで動かしている。

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=6
deployment.apps/web created
$ kubectl get pods -o custom-columns=NAME:.metadata.name,NODE:.spec.nodeName
NAME                   NODE
web-689b9bdbdd-dmx88   node1
web-689b9bdbdd-dv4xk   node2
web-689b9bdbdd-tbfrb   node1
web-689b9bdbdd-xbq6k   node2
web-689b9bdbdd-zcfmf   node2
web-689b9bdbdd-zkkfm   node1
```

6 つの Pod が 3 つずつ 2 つのノードに分かれた。置き先に条件を付けたいときは、Pod に書き足す。

| 書くもの | 決められること |
|---|---|
| `nodeSelector` | ラベルが付いたノードだけに置く |
| `affinity` | ノードや、ほかの Pod との関係で、置く、または避ける。「必ず」と「できれば」を選べる |
| `tolerations` | ノードに付いたテイントを許可して、そのノードに置けるようにする |
| `topologySpreadConstraints` | ノードやゾーンの間で、Pod の数が偏らないようにする |

これらは[「`nodeSelector` / `affinity` / `tolerations`: Pod を置くノードを決める」](placement.md)で説明する。ノードの側から Pod の置き先を制御する操作は、[「`kubectl cordon` / `kubectl drain`: ノードを保守する」](drain.md)で説明する。Pod の数そのものを負荷に合わせて変える方法は、[「`kubectl autoscale`: 負荷に応じて Pod を増やす」](autoscale.md)で説明する。

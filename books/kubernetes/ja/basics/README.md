# 基本的な使い方

Docker に慣れていれば、`docker run -d nginx` から始めたくなる。Kubernetes で同じことをする最短の方法は `kubectl run` で、Pod が一つ動く。ところが、この Pod は消えても誰も作り直さないし、ほかの Pod から呼ぶための名前も付かない。実際の運用では、動かす役は Pod や Deployment が、届かせる役は Service が担う。調べるときは、`kubectl get` などのコマンドを使う。

![Pod を直接作る方法と、Deployment を通して作る方法。Service は Pod の手前に置く](../images/basics-flow.svg)

動かす方法は二つある。`kubectl run` は Pod を 1 つだけ作る。`kubectl create deployment` は Deployment を作り、Deployment が ReplicaSet を通して指定した数の Pod を保つ。この二つのうち、Pod が消えたときに作り直されるのは、Deployment を通した場合だけである。

調べるのは、`kubectl get`、`kubectl describe`、`kubectl logs` の三つで、Pod を持つリソースなら、種類が変わってもそのまま使える。

Pod は作り直されるたびに IP アドレスが変わるので、Pod を直接呼ぶと、次に作り直されたときに届かなくなる。Service は、同じ役割の Pod の手前に置く、名前と IP アドレスが変わらない窓口である。`kubectl expose` で、Deployment の手前に Service を置く。

この章の実行例はすべて `default` 名前空間で動かす。名前空間は[「名前空間」](../manifest/namespaces.md)で説明する。

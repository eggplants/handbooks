# `kubectl cordon` / `kubectl drain`: ノードを保守する

ノードの OS を更新したい。カーネルを入れ替えたい。ノードを再起動すれば、そこで動いている Pod も止まる。いきなり止めるのではなく、新しい Pod を置かないようにして、動いている Pod を、先にほかのノードで動かし直しておきたい。その手順を行うのが、`kubectl cordon` と `kubectl drain` である。

この節の例は `node1` と `node2` の 2 ノードのクラスターで動かしている。

## `kubectl cordon`: 新しい Pod を置かせない

`kubectl cordon` は、ノードに「新しい Pod を置かない」という印を付ける。すでに動いている Pod はそのままである。印を付けたノードの `STATUS` には、`SchedulingDisabled` が付く。

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=4
deployment.apps/web created
$ kubectl cordon node2
node/node2 cordoned
$ kubectl get nodes
NAME    STATUS                     ROLES           AGE    VERSION
node1   Ready                      control-plane   12m    v1.37.2+k3s1
node2   Ready,SchedulingDisabled   <none>          102s   v1.37.2+k3s1
$ kubectl get pods -o custom-columns=NAME:.metadata.name,NODE:.spec.nodeName
NAME                   NODE
web-689b9bdbdd-88fq4   node2
web-689b9bdbdd-jrpgb   node1
web-689b9bdbdd-rtgjw   node1
web-689b9bdbdd-szvjr   node2
```

Pod は `node2` のものもそのまま残っている。Pod の数を増やすと、新しい Pod は、`node1` にだけ置かれる。

```console
$ kubectl scale deployment web --replicas=6
deployment.apps/web scaled
$ kubectl get pods -o custom-columns=NAME:.metadata.name,NODE:.spec.nodeName
NAME                   NODE
web-689b9bdbdd-4xzw5   node1
web-689b9bdbdd-88fq4   node2
web-689b9bdbdd-hcggk   node1
web-689b9bdbdd-jrpgb   node1
web-689b9bdbdd-rtgjw   node1
web-689b9bdbdd-szvjr   node2
```

印を外すのは `kubectl uncordon` である。

```console
$ kubectl uncordon node2
node/node2 uncordoned
```

## `kubectl drain`: Pod を追い出す

`kubectl drain` は、ノードに `cordon` の印を付けたうえで、そこで動いている Pod を、追い出す。追い出された Pod は、所有者の ReplicaSet などが、ほかのノードに作り直す。

```console
$ kubectl drain node2 --ignore-daemonsets
node/node2 cordoned
Warning: ignoring DaemonSet-managed Pods: kube-system/svclb-traefik-0468dc76-zsz9h
evicting pod default/web-689b9bdbdd-szvjr
evicting pod default/web-689b9bdbdd-88fq4
pod/web-689b9bdbdd-88fq4 evicted
pod/web-689b9bdbdd-szvjr evicted
node/node2 drained
$ kubectl get pods -o custom-columns=NAME:.metadata.name,NODE:.spec.nodeName
NAME                   NODE
web-689b9bdbdd-4xzw5   node1
web-689b9bdbdd-6gj2f   node1
web-689b9bdbdd-hcggk   node1
web-689b9bdbdd-jrpgb   node1
web-689b9bdbdd-qnrbl   node1
web-689b9bdbdd-rtgjw   node1
$ kubectl get nodes
NAME    STATUS                     ROLES           AGE    VERSION
node1   Ready                      control-plane   12m    v1.37.2+k3s1
node2   Ready,SchedulingDisabled   <none>          104s   v1.37.2+k3s1
```

`--ignore-daemonsets` は、DaemonSet が作った Pod を追い出さずに、無視する指定である。DaemonSet の Pod は追い出しても、すぐに同じノードに作り直されるので、通常は無視する。この指定がないと、`kubectl drain` はエラーになる。追い出された Pod の代わりが `node1` に作られ、`web` の Pod はすべて `node1` で動いている。

保守が終わったら、`kubectl uncordon` で、ノードを戻す。

```console
$ kubectl uncordon node2
node/node2 uncordoned
```

## 追い出せない Pod

`kubectl drain` は、所有者のいない Pod を追い出さない。追い出すと、誰も作り直さず、消えてしまうからである。

```console
$ kubectl run lonely --image=nginx:1.29 --overrides='{"spec":{"nodeName":"node2"}}'
pod/lonely created
$ kubectl drain node2 --ignore-daemonsets
node/node2 cordoned
error: unable to drain node "node2" due to error: cannot delete Pods that declare no controller (use --force to override): default/lonely, continuing command...
There are pending nodes to be drained:
 node2
cannot delete Pods that declare no controller (use --force to override): default/lonely
```

エラーに出た Pod を消してよいなら、`--force` を付ける。

## PodDisruptionBudget: 同時に止めてよい数を決める

保守のたびに、サービスを提供する Pod が一度に止まっては困る。PodDisruptionBudget は、自発的な追い出しで、同時に止めてよい Pod の数を決める。`kubectl drain` の追い出しもこれに従う。

まず、`node2` を戻して、Pod を両方のノードに置き直す。そのうえで、`web` の Pod が 6 つのうち 6 つを、常に動かしておくように指定する。

```console
$ kubectl delete pod lonely
pod "lonely" deleted from default namespace
$ kubectl uncordon node2
node/node2 uncordoned
$ kubectl rollout restart deployment/web
deployment.apps/web restarted
$ kubectl create poddisruptionbudget web --selector=app=web --min-available=6
poddisruptionbudget.policy/web created
$ kubectl get poddisruptionbudget
NAME   MIN AVAILABLE   MAX UNAVAILABLE   ALLOWED DISRUPTIONS   AGE
web    6               N/A               0                     0s
```

`ALLOWED DISRUPTIONS` が 0 なので、1 つでも止めると、予算を超える。`kubectl drain` は、追い出しを断られて、待ちつづける。ここでは、6 秒で諦めさせる。

```console
$ kubectl drain node2 --ignore-daemonsets --timeout=6s
node/node2 cordoned
Warning: ignoring DaemonSet-managed Pods: kube-system/svclb-traefik-0468dc76-zsz9h
evicting pod default/web-5699b4ff8-z9r5n
evicting pod default/web-5699b4ff8-28ht8
evicting pod default/web-5699b4ff8-whn9l
error when evicting pods/"web-5699b4ff8-z9r5n" -n "default" (will retry after 5s): Cannot evict pod as it would violate the pod's disruption budget.
error when evicting pods/"web-5699b4ff8-whn9l" -n "default" (will retry after 5s): Cannot evict pod as it would violate the pod's disruption budget.
error when evicting pods/"web-5699b4ff8-28ht8" -n "default" (will retry after 5s): Cannot evict pod as it would violate the pod's disruption budget.
evicting pod default/web-5699b4ff8-z9r5n
evicting pod default/web-5699b4ff8-28ht8
evicting pod default/web-5699b4ff8-whn9l
error when evicting pods/"web-5699b4ff8-28ht8" -n "default" (will retry after 5s): Cannot evict pod as it would violate the pod's disruption budget.
error when evicting pods/"web-5699b4ff8-z9r5n" -n "default" (will retry after 5s): Cannot evict pod as it would violate the pod's disruption budget.
error when evicting pods/"web-5699b4ff8-whn9l" -n "default" (will retry after 5s): Cannot evict pod as it would violate the pod's disruption budget.
evicting pod default/web-5699b4ff8-28ht8
evicting pod default/web-5699b4ff8-z9r5n
evicting pod default/web-5699b4ff8-whn9l
There are pending pods in node "node2" when an error occurred: [error when evicting pods/"web-5699b4ff8-28ht8" -n "default": global timeout reached: 6s, error when evicting pods/"web-5699b4ff8-z9r5n" -n "default": global timeout reached: 6s, error when evicting pods/"web-5699b4ff8-whn9l" -n "default": global timeout reached: 6s]
pod/web-5699b4ff8-28ht8
pod/web-5699b4ff8-whn9l
pod/web-5699b4ff8-z9r5n
error: unable to drain node "node2" due to error: [error when evicting pods/"web-5699b4ff8-28ht8" -n "default": global timeout reached: 6s, error when evicting pods/"web-5699b4ff8-z9r5n" -n "default": global timeout reached: 6s, error when evicting pods/"web-5699b4ff8-whn9l" -n "default": global timeout reached: 6s], continuing command...
There are pending nodes to be drained:
 node2
error when evicting pods/"web-5699b4ff8-28ht8" -n "default": global timeout reached: 6s
error when evicting pods/"web-5699b4ff8-z9r5n" -n "default": global timeout reached: 6s
error when evicting pods/"web-5699b4ff8-whn9l" -n "default": global timeout reached: 6s
```

予算を緩めると、同時に止めてよい Pod の数が増えるので、追い出しが進む。

```console
$ kubectl patch poddisruptionbudget web -p '{"spec":{"minAvailable":4}}'
poddisruptionbudget.policy/web patched
$ kubectl drain node2 --ignore-daemonsets
node/node2 already cordoned
Warning: ignoring DaemonSet-managed Pods: kube-system/svclb-traefik-0468dc76-zsz9h
evicting pod default/web-5699b4ff8-z9r5n
evicting pod default/web-5699b4ff8-28ht8
evicting pod default/web-5699b4ff8-whn9l
pod/web-5699b4ff8-whn9l evicted
pod/web-5699b4ff8-z9r5n evicted
pod/web-5699b4ff8-28ht8 evicted
node/node2 drained
$ kubectl uncordon node2
node/node2 uncordoned
```

# `kubectl cordon` / `kubectl drain`: maintain a node

You want to update a node's OS or replace its kernel. When you reboot a node, the Pods running on it stop as well. Instead of stopping the node abruptly, you want to stop placing new Pods on it and first rerun the running Pods on other nodes. `kubectl cordon` and `kubectl drain` carry out that procedure.

The examples in this section ran on a two-node cluster of `node1` and `node2`.

## `kubectl cordon`: stop placing new Pods

`kubectl cordon` marks a node as "do not place new Pods". Pods that are already running stay as they are. A node with the mark shows `SchedulingDisabled` in `STATUS`.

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

The Pods on `node2` also remain as they are. If you increase the number of Pods, the new Pods are placed only on `node1`.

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

You remove the mark with `kubectl uncordon`.

```console
$ kubectl uncordon node2
node/node2 uncordoned
```

## `kubectl drain`: evict Pods

`kubectl drain` marks the node with `cordon` and then evicts the Pods running on it. The owners of the evicted Pods, such as the ReplicaSet, recreate them on other nodes.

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

`--ignore-daemonsets` tells the command to ignore, rather than evict, the Pods that a DaemonSet created. A DaemonSet Pod is recreated on the same node right after you evict it, so you normally ignore them. Without this option, `kubectl drain` fails with an error. Replacements for the evicted Pods were created on `node1`, and all the `web` Pods now run on `node1`.

When the maintenance is done, bring the node back with `kubectl uncordon`.

```console
$ kubectl uncordon node2
node/node2 uncordoned
```

## Pods that cannot be evicted

`kubectl drain` does not evict Pods that have no owner. If it did, nobody would recreate them, and they would simply disappear.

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

If it is fine to delete the Pod named in the error, add `--force`.

## PodDisruptionBudget: set how many Pods may stop at once

At each maintenance, it is a problem if the Pods that serve the application stop all at once. A PodDisruptionBudget sets how many Pods may be stopped at the same time by voluntary evictions. The evictions by `kubectl drain` follow it too.

First, bring `node2` back and place the Pods on both nodes again. Then specify that all six `web` Pods must be running at all times.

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

`ALLOWED DISRUPTIONS` is 0, so stopping even one Pod would exceed the budget. `kubectl drain` has its evictions refused and keeps waiting. Here, it is made to give up after 6 seconds.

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

If you loosen the budget, the number of Pods that may be stopped at the same time increases, so the eviction proceeds.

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

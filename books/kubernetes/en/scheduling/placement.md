# `nodeSelector` / `affinity` / `tolerations`: decide which node a Pod runs on

You want to run on a node that has an SSD. You want to keep the Pods of the same application on separate nodes. You do not want other Pods placed on a node that you reserved for a specific purpose. When the scheduler's default behavior is not enough, you write conditions on the Pod or the node.

The examples in this section ran on a two-node cluster of `node1` and `node2`.

## `nodeSelector`: place a Pod on a node with a label

Nodes can have labels too. Label `node2` with `disk=ssd`.

```console
$ kubectl label node node2 disk=ssd
node/node2 labeled
$ kubectl get nodes -L disk
NAME    STATUS   ROLES           AGE   VERSION        DISK
node1   Ready    control-plane   11m   v1.37.2+k3s1
node2   Ready    <none>          68s   v1.37.2+k3s1   ssd
```

If you write a node label in the Pod's `spec.nodeSelector`, the Pod is placed only on nodes that match that condition.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: ssd-pod
spec:
  nodeSelector:
    disk: ssd
  containers:
    - name: app
      image: nginx:1.29
```

```console
$ kubectl apply -f ssd.yaml
pod/ssd-pod created
$ kubectl get pod ssd-pod -o wide
NAME      READY   STATUS    RESTARTS   AGE   IP          NODE    NOMINATED NODE   READINESS GATES
ssd-pod   1/1     Running   0          1s    10.42.3.6   node2   <none>           <none>
```

If no node matches, the Pod stays `Pending`. In a cluster that has no node with `disk=hdd`, try specifying `disk: hdd`.

```console
$ kubectl run hdd-pod --image=nginx:1.29 --overrides='{"spec":{"nodeSelector":{"disk":"hdd"}}}'
pod/hdd-pod created
$ kubectl get pod hdd-pod
NAME      READY   STATUS    RESTARTS   AGE
hdd-pod   0/1     Pending   0          4s
$ kubectl describe pod hdd-pod | sed -n '/^Events:/,$p'
Events:
  Type     Reason            Age   From               Message
  ----     ------            ----  ----               -------
  Warning  FailedScheduling  4s    default-scheduler  0/2 nodes are available: 2 node(s) didn't match Pod's node affinity/selector. preemption: 0/2 nodes are available: 2 Preemption is not helpful for scheduling.
```

## `affinity`: write softer conditions

`nodeSelector` can place a Pod only on a node that satisfies the condition. With `affinity`, you can write "must" conditions and "preferably" conditions separately.

| Key | Meaning |
|---|---|
| `requiredDuringSchedulingIgnoredDuringExecution` | A condition that must be met. If no node meets it, the Pod becomes `Pending` |
| `preferredDuringSchedulingIgnoredDuringExecution` | A condition that should be met if possible. The larger the `weight` (1 to 100), the higher the priority. The Pod is placed even if no node meets it |

`IgnoredDuringExecution` in the names means that if a node's labels change after the Pod has started running, the Pod is not evicted.

A Pod that prefers `disk=ssd` nodes but should still run without one is written like this.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: prefer-ssd
spec:
  affinity:
    nodeAffinity:
      preferredDuringSchedulingIgnoredDuringExecution:
        - weight: 100
          preference:
            matchExpressions:
              - key: disk
                operator: In
                values: [ssd]
  containers:
    - name: app
      image: nginx:1.29
```

```console
$ kubectl apply -f prefer-ssd.yaml
pod/prefer-ssd created
$ kubectl get pod prefer-ssd -o wide
NAME         READY   STATUS    RESTARTS   AGE   IP          NODE    NOMINATED NODE   READINESS GATES
prefer-ssd   1/1     Running   0          0s    10.42.3.7   node2   <none>           <none>
```

The `operator` in `matchExpressions` can be `In`, `NotIn`, `Exists`, `DoesNotExist`, `Gt`, or `Lt`.

## `podAntiAffinity` / `topologySpreadConstraints`: spread Pods apart

If Pods of the same application gather on one node, they all stop when that node stops. `podAntiAffinity` avoids nodes that already have a Pod with the same label. `topologyKey` decides the unit to avoid, and `kubernetes.io/hostname` means per node.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: anti
spec:
  replicas: 3
  selector:
    matchLabels:
      app: anti
  template:
    metadata:
      labels:
        app: anti
    spec:
      affinity:
        podAntiAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            - labelSelector:
                matchLabels:
                  app: anti
              topologyKey: kubernetes.io/hostname
      containers:
        - name: app
          image: nginx:1.29
```

```console
$ kubectl apply -f anti.yaml
deployment.apps/anti created
$ kubectl get pods -l app=anti -o wide
NAME                    READY   STATUS    RESTARTS   AGE   IP            NODE     NOMINATED NODE   READINESS GATES
anti-6c76f97875-cm8sq   1/1     Running   0          8s    10.42.0.101   node1    <none>           <none>
anti-6c76f97875-k6nwz   1/1     Running   0          8s    10.42.3.8     node2    <none>           <none>
anti-6c76f97875-p8248   0/1     Pending   0          8s    <none>        <none>   <none>           <none>
```

There are only two nodes, so the third Pod has nowhere to go and becomes `Pending`. You wrote a "must" condition, so the Pod waits when there is no place for it.

```console
$ kubectl describe pod/anti-6c76f97875-p8248 | sed -n '/^Events:/,$p'
Events:
  Type     Reason            Age   From               Message
  ----     ------            ----  ----               -------
  Warning  FailedScheduling  8s    default-scheduler  0/2 nodes are available: 2 node(s) didn't match pod anti-affinity rules. preemption: 0/2 nodes are available: 2 No preemption victims found for incoming pod.
```

`topologySpreadConstraints` sets an upper limit on how uneven the Pod counts may be. `maxSkew` is the difference in Pod counts that you allow between nodes. With `whenUnsatisfiable: DoNotSchedule`, if the only possible placements make the difference exceed the limit, the Pod is not placed and stays `Pending`. Unlike `podAntiAffinity`, even when there are more Pods than nodes, a Pod can be placed if some placement keeps the difference within the limit.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: spread
spec:
  replicas: 5
  selector:
    matchLabels:
      app: spread
  template:
    metadata:
      labels:
        app: spread
    spec:
      topologySpreadConstraints:
        - maxSkew: 1
          topologyKey: kubernetes.io/hostname
          whenUnsatisfiable: DoNotSchedule
          labelSelector:
            matchLabels:
              app: spread
      containers:
        - name: app
          image: nginx:1.29
```

```console
$ kubectl delete deployment anti
deployment.apps "anti" deleted from default namespace
$ kubectl apply -f spread.yaml
deployment.apps/spread created
$ kubectl get pods -l app=spread -o custom-columns=NAME:.metadata.name,NODE:.spec.nodeName
NAME                      NODE
spread-6784b5c877-8f6fr   node2
spread-6784b5c877-bb99z   node2
spread-6784b5c877-gzzpb   node1
spread-6784b5c877-rnxzv   node1
spread-6784b5c877-v4km4   node2
```

Five Pods split into three and two. The difference is within 1.

## Taints and `tolerations`: make a node that Pods cannot use

To reject Pods from the node's side, you add a taint. A taint has the form `key=value:effect`, and you add it with `kubectl taint`. Reserve `node2` for the purpose `dedicated=batch`, so that Pods without permission are not placed on it.

```console
$ kubectl taint nodes node2 dedicated=batch:NoSchedule
node/node2 tainted
$ kubectl describe node node2 | grep Taints
Taints:             dedicated=batch:NoSchedule
```

There are three effects.

| Effect | Meaning |
|---|---|
| `NoSchedule` | Do not place new Pods that lack permission. Pods that are already running stay as they are |
| `PreferNoSchedule` | Avoid placing Pods that lack permission, if possible |
| `NoExecute` | Do not place new Pods that lack permission, and also evict the Pods that are already running without permission |

Pods without permission are placed only on `node1`.

```console
$ kubectl delete deployment spread
deployment.apps "spread" deleted from default namespace
$ kubectl create deployment plain --image=nginx:1.29 --replicas=4
deployment.apps/plain created
$ kubectl get pods -l app=plain -o custom-columns=NAME:.metadata.name,NODE:.spec.nodeName
NAME                    NODE
plain-9d7c77b74-94c8t   node1
plain-9d7c77b74-kzrlr   node1
plain-9d7c77b74-x7hsm   node1
plain-9d7c77b74-zcc5d   node1
```

For a Pod to tolerate a taint, you write `tolerations`.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: batch-pod
spec:
  tolerations:
    - key: dedicated
      operator: Equal
      value: batch
      effect: NoSchedule
  nodeSelector:
    disk: ssd
  containers:
    - name: app
      image: nginx:1.29
```

```console
$ kubectl apply -f batch.yaml
pod/batch-pod created
$ kubectl get pod batch-pod -o wide
NAME        READY   STATUS    RESTARTS   AGE   IP           NODE    NOMINATED NODE   READINESS GATES
batch-pod   1/1     Running   0          1s    10.42.3.12   node2   <none>           <none>
```

`tolerations` is permission to be placed on a node that has the taint. It is not an instruction to place the Pod on that node. To fix the destination as `node2`, `nodeSelector` is also written. To remove a taint, add `-` after the key and effect.

```console
$ kubectl taint nodes node2 dedicated=batch:NoSchedule-
node/node2 untainted
```

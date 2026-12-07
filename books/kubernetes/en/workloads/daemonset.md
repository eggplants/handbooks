# DaemonSet: run on every node

An agent that collects logs, or one that monitors the state of a node, should run once on each node. Even if you create as many Pods as there are nodes with a Deployment, two Pods might be placed on the same node. A DaemonSet is a resource that places one Pod on each node. When nodes are added, Pods are added, and when nodes are removed, their Pods disappear.

The examples in this section ran on a two-node cluster: `node1` with `node2` added.

## Looking at a DaemonSet

`svclb-traefik`, which k3s uses for Traefik, is a DaemonSet.

```console
$ kubectl get daemonset --namespace kube-system
NAME                     DESIRED   CURRENT   READY   UP-TO-DATE   AVAILABLE   NODE SELECTOR   AGE
svclb-traefik-0468dc76   2         2         2       2            2           <none>          9m7s
```

`DESIRED` is the number of nodes that should have a Pod, `CURRENT` is the number of Pods created, and `READY` is the number of Pods that are ready. There are two nodes, so all of them are 2.

## Creating a DaemonSet

Create a DaemonSet that prints the name of the node its Pod runs on. The node name comes from `spec.nodeName` through `fieldRef`, which passes a Pod field to an environment variable.

```yaml
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: node-info
spec:
  selector:
    matchLabels:
      app: node-info
  template:
    metadata:
      labels:
        app: node-info
    spec:
      containers:
        - name: app
          image: busybox:1.37
          args: [sh, -c, "while true; do echo running on $NODE_NAME; sleep 30; done"]
          env:
            - name: NODE_NAME
              valueFrom:
                fieldRef:
                  fieldPath: spec.nodeName
```

Unlike a Deployment, there is no `replicas`. The number of Pods is determined by the number of nodes.

```console
$ kubectl apply -f node-info.yaml
daemonset.apps/node-info created
$ kubectl get pods -l app=node-info -o wide
NAME              READY   STATUS    RESTARTS   AGE   IP           NODE    NOMINATED NODE   READINESS GATES
node-info-2dggj   1/1     Running   0          1s    10.42.0.89   node1   <none>           <none>
node-info-4xzkm   1/1     Running   0          1s    10.42.2.3    node2   <none>           <none>
$ kubectl logs -l app=node-info --prefix
[pod/node-info-4xzkm/app] running on node2
[pod/node-info-2dggj/app] running on node1
```

One Pod was created per node, and each prints the name of its own node. `--prefix` adds the names of the Pod and container to each log line.

## Placing Pods on only some nodes

With `nodeSelector`, you can place Pods only on nodes that have a label. Label `node2` with `role=edge`, and create a DaemonSet that runs only on nodes with `role=edge`.

```yaml
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: edge-info
spec:
  selector:
    matchLabels:
      app: edge-info
  template:
    metadata:
      labels:
        app: edge-info
    spec:
      nodeSelector:
        role: edge
      containers:
        - name: app
          image: busybox:1.37
          args: [sleep, "3600"]
```

```console
$ kubectl label node node2 role=edge
node/node2 labeled
$ kubectl apply -f edge-info.yaml
daemonset.apps/edge-info created
$ kubectl get daemonset edge-info
NAME        DESIRED   CURRENT   READY   UP-TO-DATE   AVAILABLE   NODE SELECTOR   AGE
edge-info   1         1         1       1            1           role=edge       1s
$ kubectl get pods -l app=edge-info -o wide
NAME              READY   STATUS    RESTARTS   AGE   IP          NODE    NOMINATED NODE   READINESS GATES
edge-info-gcwxh   1/1     Running   0          1s    10.42.2.4   node2   <none>           <none>
```

`DESIRED` is 1, and the Pod was created only on `node2`.

## Placing Pods on control plane nodes

The control plane nodes of a cluster created with kubeadm have a taint called `node-role.kubernetes.io/control-plane:NoSchedule`. A taint is a mark that keeps Pods that do not meet its condition from being placed on that node. When you want a DaemonSet to place Pods on control plane nodes too, you allow that taint with `tolerations`. The server node of k3s does not have this taint, so a Pod is placed there without any extra setting.

```console
$ kubectl describe node node1 | grep Taints
Taints:             <none>
```

[`nodeSelector` / `affinity` / `tolerations`: decide which node a Pod runs on](../scheduling/placement.md) explains taints and `tolerations`.

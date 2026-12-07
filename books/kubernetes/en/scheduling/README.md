# Scheduling and scaling

If you run six Pods with a Deployment, which nodes are the six Pods placed on? The one that decides is kube-scheduler in the control plane. Each time the scheduler finds a Pod that has no node assigned, it chooses a destination in two stages.

![Narrow the nodes down by conditions, score the remaining nodes, and place the Pod on the node with the highest score](../images/scheduling-steps.svg)

The first stage is filtering, which removes the nodes where the Pod cannot be placed. Nodes without enough free capacity to satisfy `requests`, nodes that do not match `nodeSelector`, and nodes with a taint that the Pod does not tolerate are removed. In the next stage, the remaining nodes are scored. Nodes earn points on criteria such as not concentrating Pods on particular nodes and preferring nodes that already have the image, and the Pod is placed on the node with the highest score.

If you specify nothing, Pods are spread almost evenly across the nodes. The examples in this chapter ran on a two-node cluster of `node1` and `node2`. The exception is [`kubectl autoscale`: add Pods as the load grows](autoscale.md), which ran on one node.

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

The six Pods split into three on each of the two nodes. When you want to put conditions on where a Pod goes, you add them to the Pod.

| What you write | What it lets you decide |
|---|---|
| `nodeSelector` | Place the Pod only on nodes that have a label |
| `affinity` | Place the Pod on, or keep it away from, nodes or other Pods, depending on their relationship to it. You can choose "must" or "preferably" |
| `tolerations` | Allow a taint on a node so that the Pod can be placed on that node |
| `topologySpreadConstraints` | Keep the number of Pods from being uneven across nodes or zones |

[`nodeSelector` / `affinity` / `tolerations`: decide which node a Pod runs on](placement.md) explains these. [`kubectl cordon` / `kubectl drain`: maintain a node](drain.md) explains how to control where Pods go from the node's side. [`kubectl autoscale`: add Pods as the load grows](autoscale.md) explains how to change the number of Pods itself to match the load.

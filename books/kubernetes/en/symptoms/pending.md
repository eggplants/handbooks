# A Pod stuck in Pending

You created a Pod, but it does not start. While a Pod's phase is `Pending`, the API server has accepted the Pod, but its containers are not running yet. That includes waiting to be scheduled as well as preparing volumes and pulling images, and the `STATUS` column shows the stage that has been reached as `Pending` or `ContainerCreating`. You can tell which one the Pod is waiting for by reading `Events`.

## `FailedScheduling`: no node can take the Pod

When the scheduler cannot find a place for the Pod, `FailedScheduling` appears in `Events`. `0/1 nodes are available` in the message means that, of one node, zero are usable. After it come the reasons for exclusion, with the number of nodes each one applies to.

| Message | Cause | Where to look |
|---|---|---|
| `Insufficient cpu`, `Insufficient memory` | There is not enough free capacity for `requests` | [`resources`: allocate CPU and memory](../workloads/resources.md) |
| `didn't match Pod's node affinity/selector` | No node matches `nodeSelector` or `nodeAffinity` | [`nodeSelector` / `affinity` / `tolerations`: decide which node a Pod runs on](../scheduling/placement.md) |
| `had untolerated taint(s)` | The Pod does not tolerate a node's taint | Same as above |
| `didn't match pod anti-affinity rules` | No node satisfies `podAntiAffinity` | Same as above |
| `persistentvolumeclaim "…" not found` | The PVC it uses does not exist | [PersistentVolumeClaim: use storage that persists](../storage/pvc.md) |

If you add a taint to a node and create a Pod that does not tolerate it, you get the following. Here, in a cluster with only `node1`, you add a taint to `node1` that keeps Pods without a toleration from being placed.

```console
$ kubectl taint nodes node1 maintenance=true:NoSchedule
node/node1 tainted
$ kubectl run tainted --image=nginx:1.29
pod/tainted created
$ kubectl describe pod tainted | sed -n '/^Events:/,$p'
Events:
  Type     Reason            Age   From               Message
  ----     ------            ----  ----               -------
  Warning  FailedScheduling  3s    default-scheduler  0/1 nodes are available: 1 node(s) had untolerated taint(s). preemption: 0/1 nodes are available: 1 Preemption is not helpful for scheduling.
$ kubectl taint nodes node1 maintenance=true:NoSchedule-
node/node1 untainted
```

When you remove the taint, the Pod is placed and starts running.

A Pod that uses a PVC that does not exist stops at scheduling because the PVC cannot be found.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: nopvc
spec:
  containers:
    - name: app
      image: nginx:1.29
      volumeMounts:
        - name: data
          mountPath: /data
  volumes:
    - name: data
      persistentVolumeClaim:
        claimName: no-such-claim
```

```console
$ kubectl apply -f nopvc.yaml
pod/nopvc created
$ kubectl describe pod nopvc | sed -n '/^Events:/,$p'
Events:
  Type     Reason            Age   From               Message
  ----     ------            ----  ----               -------
  Warning  FailedScheduling  4s    default-scheduler  0/1 nodes are available: persistentvolumeclaim "no-such-claim" not found. not found
```

From the message `persistentvolumeclaim "no-such-claim" not found`, you can suspect that the PVC's name is wrong or that you forgot to create it.

## Stuck in `ContainerCreating`

Sometimes a Pod has a node but stays in `ContainerCreating`. The kubelet is stuck in the preparation before it creates the container. One cause is volume mounting. Create a Pod that mounts a ConfigMap that does not exist.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: nocm
spec:
  containers:
    - name: app
      image: nginx:1.29
      volumeMounts:
        - name: cfg
          mountPath: /cfg
  volumes:
    - name: cfg
      configMap:
        name: missing
```

```console
$ kubectl apply -f nocm.yaml
pod/nocm created
$ kubectl get pod nocm
NAME   READY   STATUS              RESTARTS   AGE
nocm   0/1     ContainerCreating   0          8s
$ kubectl describe pod nocm | sed -n '/^Events:/,$p'
Events:
  Type     Reason       Age              From               Message
  ----     ------       ----             ----               -------
  Normal   Scheduled    8s               default-scheduler  Successfully assigned default/nocm to node1
  Warning  FailedMount  0s (x5 over 7s)  kubelet            MountVolume.SetUp failed for volume "cfg" : configmap "missing" not found
```

After `Scheduled`, the `FailedMount` line from the kubelet shows that the ConfigMap `missing` was not found. If you create the ConfigMap, the kubelet retries and the Pod starts.

```console
$ kubectl create configmap missing --from-literal=key=value
configmap/missing created
$ kubectl get pod nocm
NAME   READY   STATUS    RESTARTS   AGE
nocm   1/1     Running   0          16s
```

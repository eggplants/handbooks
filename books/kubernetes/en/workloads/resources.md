# `resources`: allocate CPU and memory

The CPU and memory of a node are limited. For the scheduler to choose a node for a Pod, it must know how much the Pod needs. Without `requests`, the scheduler packs Pods onto nodes without knowing how much each one needs. Without `limits`, one container can use up the node's memory and affect other Pods on the same node. You tell Kubernetes how much a container needs, and the upper limit it may use, by writing them in `resources`.

## `requests` / `limits`

You write two things in `resources`.

| Key | Meaning |
|---|---|
| `requests` | The amount the container needs. The scheduler places the Pod only on a node that has this amount free |
| `limits` | The upper limit the container may use. When CPU reaches the limit, processing slows down, and when memory exceeds the limit, the container is killed |

CPU is expressed as `1` for one core and `500m` for 0.5 cores. `m` is a unit of one thousandth. You write memory in units that are powers of two, such as `128Mi` and `1Gi`. Units without an `i`, such as `128M`, are powers of ten and mean a slightly different amount.

```yaml
resources:
  requests:
    cpu: 250m
    memory: 128Mi
  limits:
    cpu: 500m
    memory: 256Mi
```

## If `requests` cannot be met, the Pod does not run

If you write in `requests` more CPU than any node has free, the scheduler cannot find a node to place the Pod on. Try creating a Pod that requests 100 cores.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: big-demo
spec:
  containers:
    - name: app
      image: nginx:1.29
      resources:
        requests:
          cpu: "100"
```

```console
$ kubectl apply -f big.yaml
pod/big-demo created
$ kubectl get pod big-demo
NAME       READY   STATUS    RESTARTS   AGE
big-demo   0/1     Pending   0          4s
$ kubectl describe pod big-demo | sed -n '/^Events:/,$p'
Events:
  Type     Reason            Age   From               Message
  ----     ------            ----  ----               -------
  Warning  FailedScheduling  4s    default-scheduler  0/1 nodes are available: 1 Insufficient cpu. preemption: 0/1 nodes are available: 1 Preemption is not helpful for scheduling.
```

The Pod stays `Pending`. A `FailedScheduling` event reports that there is not enough CPU. [A Pod stuck in Pending](../symptoms/pending.md) also explains why a Pod becomes `Pending` and how to tell the causes apart.

## Exceeding the memory `limits` gives `OOMKilled`

When a container exceeds its memory limit, the kernel kills the container's process. Try writing 100 MB in a Pod whose memory limit is 30Mi. `/dev/shm` is a file system in memory, so what you write counts as the container's memory.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: oom-demo
spec:
  restartPolicy: Never
  containers:
    - name: app
      image: busybox:1.37
      args: [sh, -c, "dd if=/dev/zero of=/dev/shm/fill bs=1M count=100; sleep 5"]
      resources:
        limits:
          memory: 30Mi
```

```console
$ kubectl apply -f oom.yaml
pod/oom-demo created
$ kubectl get pod oom-demo
NAME       READY   STATUS      RESTARTS   AGE
oom-demo   0/1     OOMKilled   0          12s
$ kubectl describe pod oom-demo | grep -E 'Reason:|Exit Code'
      Reason:       OOMKilled
      Exit Code:    137
```

`STATUS` became `OOMKilled`. The exit code 137 means that the process was terminated by signal 9 (`SIGKILL`); it is 128 plus the signal number. If `restartPolicy` is `Always` (the default for the Pods of a Deployment), the container is restarted, exceeds the limit again, and repeats `CrashLoopBackOff`. When a container exceeds its CPU limit, it is not killed. Instead its CPU allocation is throttled, and processing slows down.

## QoS classes

From how you write `resources`, Kubernetes divides Pods into three QoS classes.

| QoS class | Condition |
|---|---|
| `Guaranteed` | Every container sets both CPU and memory `requests` and `limits` to the same values |
| `Burstable` | Not `Guaranteed`, but `requests` or `limits` is set somewhere |
| `BestEffort` | No container sets `requests` or `limits` |

When a node runs short of memory, the kubelet evicts the Pods that use more than their `requests` first. A `BestEffort` Pod has no `requests`, so everything it uses counts as excess, and it is the first candidate.

Create Pods of the three classes and check their QoS classes.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: guaranteed
spec:
  containers:
    - name: app
      image: nginx:1.29
      resources:
        requests: {cpu: 100m, memory: 64Mi}
        limits: {cpu: 100m, memory: 64Mi}
---
apiVersion: v1
kind: Pod
metadata:
  name: burstable
spec:
  containers:
    - name: app
      image: nginx:1.29
      resources:
        requests: {cpu: 100m}
---
apiVersion: v1
kind: Pod
metadata:
  name: besteffort
spec:
  containers:
    - name: app
      image: nginx:1.29
```

```console
$ kubectl delete pod big-demo oom-demo
pod "big-demo" deleted from default namespace
pod "oom-demo" deleted from default namespace
$ kubectl apply -f qos.yaml
pod/guaranteed created
pod/burstable created
pod/besteffort created
$ kubectl get pods -o custom-columns=NAME:.metadata.name,QOS:.status.qosClass
NAME         QOS
besteffort   BestEffort
burstable    Burstable
guaranteed   Guaranteed
```

## Defaults and limits per namespace

To catch Pods that forgot to set `resources`, you can create a LimitRange in a namespace. It sets defaults for when nothing is written and limits per container. A ResourceQuota sets a cap on the total CPU, memory, and number of Pods that a whole namespace can use. You use them to prevent overuse when several teams share one cluster.

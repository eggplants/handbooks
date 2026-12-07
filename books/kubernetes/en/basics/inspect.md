# `kubectl get` / `kubectl describe` / `kubectl logs`: inspect the state

Most of what you do after creating a Pod is investigation. Is it running? Which node is it on? Why does it not start? What did the application print? These three commands answer most of those questions.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
  labels:
    app: web
spec:
  containers:
    - name: nginx
      image: nginx:1.29
```

In the examples in this section, create an nginx Pod with the YAML above. The [Declaring state with manifests](../manifest/README.md) chapter explains how to write YAML.

```console
$ kubectl apply -f web.yaml
pod/web created
```

## `kubectl get`: see a list

`kubectl get` prints a list of resources of the kind you specify. If you add a name, it prints only that resource.

```console
$ kubectl get pods
NAME   READY   STATUS    RESTARTS   AGE
web    1/1     Running   0          1s
$ kubectl get pod web
NAME   READY   STATUS    RESTARTS   AGE
web    1/1     Running   0          1s
```

What the columns mean depends on the kind of resource. For a Pod, `READY` is the number of containers that are ready, `STATUS` is the state of the Pod, `RESTARTS` is the number of times its containers have restarted, and `AGE` is the time since the Pod was created.

You can write a resource kind as either `pod` or `pods`. There are also short names such as `po`. The [`kubectl explain` / `kubectl api-resources`: look up how to write a manifest](../manifest/explain.md) section shows how to check short names. If you join kinds with a comma, as in `kubectl get pods,deployments`, you can list several kinds at once.

**`kubectl get all` does not list every resource.** `all` is an alias for commonly used resources such as Pods, Services, Deployments, and ReplicaSets. It does not include ConfigMaps, Secrets, Ingresses, PersistentVolumeClaims, and others.

## `kubectl describe`: see the details

`kubectl describe` prints the details of one resource in a form that is easy for a person to read. After the state, it appends the events that relate to that resource.

```console
$ kubectl describe pod web
Name:             web
Namespace:        default
Priority:         0
Service Account:  default
Node:             node1/192.168.100.11
Start Time:       Mon, 07 Dec 2026 10:07:17 +0900
Labels:           app=web
Annotations:      <none>
Status:           Running
IP:               10.42.0.17
IPs:
  IP:  10.42.0.17
Containers:
  nginx:
    Container ID:   containerd://38199d05703c0d3cc680d06f144d66084e2bec72e935eb3b3a3a55321014df6e
    Image:          nginx:1.29
    Image ID:       docker.io/library/nginx@sha256:1881968aff6f7cdcc4b888c00a11f4ce241ad7ec957e0cb4a9e19e93a3ff87ea
    Port:           <none>
    Host Port:      <none>
    State:          Running
      Started:      Mon, 07 Dec 2026 10:07:17 +0900
    Ready:          True
    Restart Count:  0
    Environment:    <none>
    Mounts:
      /var/run/secrets/kubernetes.io/serviceaccount from kube-api-access-zddxd (ro)
Conditions:
  Type                        Status
  PodReadyToStartContainers   True
  Initialized                 True
  Ready                       True
  ContainersReady             True
  PodScheduled                True
Volumes:
  kube-api-access-zddxd:
    Type:                    Projected (a volume that contains injected data from multiple sources)
    TokenExpirationSeconds:  3607
    ConfigMapName:           kube-root-ca.crt
    Optional:                false
    DownwardAPI:             true
QoS Class:                   BestEffort
Node-Selectors:              <none>
Tolerations:                 node.kubernetes.io/not-ready:NoExecute op=Exists for 300s
                             node.kubernetes.io/unreachable:NoExecute op=Exists for 300s
Events:
  Type    Reason     Age   From               Message
  ----    ------     ----  ----               -------
  Normal  Scheduled  0s    default-scheduler  Successfully assigned default/web to node1
  Normal  Pulled     1s    kubelet            spec.containers{nginx}: Container image "nginx:1.29" already present on machine and can be accessed by the pod
  Normal  Created    1s    kubelet            spec.containers{nginx}: Container created
  Normal  Started    1s    kubelet            spec.containers{nginx}: Container started
```

There are three things to look for in the output. `Node` is the node that the Pod runs on, along with that node's IP address. `Containers` shows each container's image, state, and restart count. `Events` at the end lists, in time order, what happened to the Pod, such as the scheduler assigning the Pod and the kubelet creating and starting the container. When a Pod does not start, read `Events` first.

## `kubectl logs`: read a container's output

`kubectl logs` shows what a container wrote to standard output and standard error. The nginx container prints its startup process and the requests it receives. The output can run to dozens of lines, so narrow it to the last few lines with `--tail`.

```console
$ kubectl logs web --tail=5
2026/12/07 01:07:18 [notice] 1#1: start worker process 32
2026/12/07 01:07:18 [notice] 1#1: start worker process 33
2026/12/07 01:07:18 [notice] 1#1: start worker process 34
2026/12/07 01:07:18 [notice] 1#1: start worker process 35
2026/12/07 01:07:18 [notice] 1#1: start worker process 36
```

With `--since`, you can show only the lines newer than a given period. Here, only a few seconds have passed since the Pod was created, so `--since=1m` does not reduce the number of lines. `--tail=2` prints only the last two lines.

```console
$ kubectl logs web --since=1m --tail=2
2026/12/07 01:07:18 [notice] 1#1: start worker process 35
2026/12/07 01:07:18 [notice] 1#1: start worker process 36
```

With `-f` (`--follow`), the command keeps showing new output. Press Ctrl+C to stop it. When a Pod has more than one container, specify the container name with `-c`. The [`ImagePullBackOff` and `CrashLoopBackOff`](../symptoms/backoff.md) section explains how to see the output from before a restart after a container has restarted.

# Cluster components

Between typing `kubectl create deployment` and the moment a container starts running, who does what inside the cluster? Kubernetes is not one large program. It is a set of programs with different roles. Both the control plane components and the kubelet on each node read and write the cluster's state through the API server. Once you have this picture, the behavior of the resources in later chapters becomes easier to follow.

![kubectl and the kubelet on each node connect to the API server at the center of the control plane](../images/components.svg)

The cluster's components fall into two groups: the control plane, which makes decisions, and the nodes, which actually run the containers. In a small cluster, a single node runs both.

## The control plane

The control plane is the set of components that store the state of the whole cluster and decide which containers run where.

| Component | Role |
|---|---|
| kube-apiserver | The front door of the cluster. `kubectl` and the other components read and write state through this API server. It validates the resources it receives and stores them in etcd |
| etcd | The database that stores the cluster's state. Usually only the API server reads and writes it |
| kube-scheduler | Finds Pods that have no node assigned yet and decides which node each one runs on |
| kube-controller-manager | Runs the built-in controllers, such as those for Deployments, Nodes, and Jobs, together |

A cluster that runs on a cloud provider also has a cloud-controller-manager, which works with the provider's API. On your own machines or in a learning environment, you do not normally run it.

## Nodes

Three components run on each node.

| Component | Role |
|---|---|
| kubelet | Receives from the API server the Pods assigned to its node and asks the container runtime to start them. It reports Pod status back to the API server |
| kube-proxy | Configures the node to distribute the traffic that arrives at a Service to the Pods behind it |
| Container runtime | Actually starts the containers. containerd and CRI-O are examples |

## Reading who did what from events

Events show which component did what before a Pod ran. Create a Deployment, then list its events together with the name of the component that recorded each one (`reportingComponent`) and the kind of the resource it concerns.

```console
$ kubectl create deployment web --image=nginx:1.29
deployment.apps/web created
$ kubectl get events --sort-by=.metadata.creationTimestamp \
  -o custom-columns=FROM:.reportingComponent,OBJECT:.involvedObject.kind,REASON:.reason,MESSAGE:.message
FROM                    OBJECT       REASON              MESSAGE
default-scheduler       Pod          Scheduled           Successfully assigned default/web-689b9bdbdd-wvzvw to node1
kubelet                 Pod          Pulled              Container image "nginx:1.29" already present on machine and can be accessed by the pod
kubelet                 Pod          Created             Container created
kubelet                 Pod          Started             Container started
replicaset-controller   ReplicaSet   SuccessfulCreate    Created pod: web-689b9bdbdd-wvzvw
deployment-controller   Deployment   ScalingReplicaSet   Scaled up replica set web-689b9bdbdd from 0 to 1
```

Events are recorded only to the second, so events that happened in the same second can appear in a different order from the actual one. Read the division of work from the combination of FROM and OBJECT, not from the order of the rows. The events actually happened in this order.

1. `deployment-controller` raised the number of Pods in the ReplicaSet from 0 to 1, to match the Deployment (whose desired state is one Pod). A ReplicaSet is a resource that keeps a set number of the same Pod, and a Deployment creates it internally.
2. `replicaset-controller` created the one missing Pod. At this point the Pod has no node to run on.
3. `default-scheduler` chose the node for the Pod. `default-scheduler` is the name of the scheduler that kube-scheduler uses by default.
4. The `kubelet` on the chosen node pulled the image if necessary, then created and started the container. In this output the image was already on the node, so no pull happened.

Of the components that emitted events, `deployment-controller`, `replicaset-controller`, and `default-scheduler` belong to the control plane, and `kubelet` belongs to the node. The control plane is responsible only up to deciding which node runs the Pod and writing that decision to the API server. The `kubelet` on the node that sees what was written is what actually starts the container.

## How it looks in k3s

The examples in this book run on k3s. k3s is a Kubernetes distribution that bundles these components into one program. A single process, `k3s server`, contains the API server, the scheduler, the controllers, the kubelet, and kube-proxy, and k3s ships with containerd as the container runtime. By default it uses SQLite in place of etcd ([How k3s is organized](../k3s/README.md)).

So if you inspect the `kube-system` namespace, you will not find Pods for the API server or the scheduler. You find Pods for add-ons, which give the cluster extra features such as DNS and Ingress. A Pod whose name starts with `helm-install-` belongs to a Job that finished installing an add-on, and it stays in `Completed`. A Pod whose `RESTARTS` is not 0 was retried while the add-on was being installed. The [Namespaces](../manifest/namespaces.md) section explains namespaces.

```console
$ kubectl get pods --namespace kube-system
NAME                                      READY   STATUS      RESTARTS      AGE
coredns-577d995dff-88n5h                  1/1     Running     0             40s
helm-install-gateway-api-crd-79wmj        0/1     Completed   0             40s
helm-install-traefik-crd-tlhlp            0/1     Completed   0             40s
helm-install-traefik-xrql7                0/1     Completed   1 (30s ago)   40s
local-path-provisioner-56c6584955-t8ck5   1/1     Running     0             40s
metrics-server-778c4649b4-6zdkj           1/1     Running     0             40s
svclb-traefik-0468dc76-4vt8n              2/2     Running     0             28s
traefik-68df944ff7-lkx5q                  1/1     Running     0             28s
$ kubectl get nodes -o wide
NAME    STATUS   ROLES           AGE   VERSION        INTERNAL-IP      EXTERNAL-IP   OS-IMAGE           KERNEL-VERSION             CONTAINER-RUNTIME
node1   Ready    control-plane   46s   v1.37.2+k3s1   192.168.100.11   <none>        K3s v1.37.2+k3s1   7.3.0-11-generic (amd64)   containerd://2.3.7-k3s1
$ kubectl delete deployment web
deployment.apps "web" deleted from default namespace
```

The `CONTAINER-RUNTIME` column shows the node's container runtime. In k3s it is containerd. [How k3s is organized](../k3s/README.md) describes the k3s architecture in more detail.

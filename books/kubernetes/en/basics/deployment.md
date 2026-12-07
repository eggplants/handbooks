# `kubectl create deployment` / `kubectl scale`: maintain the number of Pods

When you created a Pod directly, it did not come back after it was deleted. A Deployment lets you declare how many of the same Pod you want to run, and Kubernetes keeps that number.

## Creating a Deployment

Create a Deployment that runs two nginx Pods.

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=2
deployment.apps/web created
$ kubectl get deployment web
NAME   READY   UP-TO-DATE   AVAILABLE   AGE
web    2/2     2            2           0s
```

`2/2` in `READY` means that two of the two Pods you want are ready. `UP-TO-DATE` is the number of Pods created from the latest template, and `AVAILABLE` is the number of Pods that are available.

Creating the Deployment also created a ReplicaSet and Pods.

```console
$ kubectl get deployment,replicaset,pods
NAME                  READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/web   2/2     2            2           0s

NAME                             DESIRED   CURRENT   READY   AGE
replicaset.apps/web-689b9bdbdd   2         2         2       0s

NAME                       READY   STATUS    RESTARTS   AGE
pod/web-689b9bdbdd-8ndgc   1/1     Running   0          0s
pod/web-689b9bdbdd-rhsdg   1/1     Running   0          0s
```

A Deployment does not create Pods directly. It creates a ReplicaSet, and the ReplicaSet keeps the specified number of Pods. Each name is built from the Deployment's name `web`, followed by a hash computed from the Pod template and then a random string for the Pod. The [Pods, ReplicaSets, and Deployments](../workloads/README.md) chapter explains this relationship in detail.

## `kubectl scale`: change the number of Pods

`kubectl scale` changes the number of Pods that run.

```console
$ kubectl scale deployment web --replicas=4
deployment.apps/web scaled
$ kubectl get pods
NAME                   READY   STATUS    RESTARTS   AGE
web-689b9bdbdd-8b4wk   1/1     Running   0          1s
web-689b9bdbdd-8ndgc   1/1     Running   0          1s
web-689b9bdbdd-rhsdg   1/1     Running   0          1s
web-689b9bdbdd-tv5sn   1/1     Running   0          1s
```

The endings of the Pod names differ, but the hash (the part after `web-`) is the same. You use the same command to scale down.

```console
$ kubectl scale deployment web --replicas=1
deployment.apps/web scaled
$ kubectl get pods
NAME                   READY   STATUS    RESTARTS   AGE
web-689b9bdbdd-8ndgc   1/1     Running   0          61s
```

When you scale down, Kubernetes chooses which Pod to stop.

## The number is kept even if you delete a Pod

If you run Pods through a Deployment, the number returns to what you declared even after you delete a Pod.

```console
$ kubectl scale deployment web --replicas=3
deployment.apps/web scaled
$ kubectl get pods
NAME                   READY   STATUS    RESTARTS   AGE
web-689b9bdbdd-8ndgc   1/1     Running   0          67s
web-689b9bdbdd-sjnmn   1/1     Running   0          6s
web-689b9bdbdd-x9q5m   1/1     Running   0          6s
$ kubectl delete pod/web-689b9bdbdd-8ndgc
pod "web-689b9bdbdd-8ndgc" deleted from default namespace
$ kubectl get pods
NAME                   READY   STATUS              RESTARTS   AGE
web-689b9bdbdd-4vzcv   0/1     ContainerCreating   0          0s
web-689b9bdbdd-sjnmn   1/1     Running             0          6s
web-689b9bdbdd-x9q5m   1/1     Running             0          6s
```

The deleted Pod is gone from the list, and a Pod with a short AGE has been created in its place.

## Deleting a Deployment deletes its Pods

When you delete a Deployment, its ReplicaSet and Pods are deleted along with it.

```console
$ kubectl delete deployment web
deployment.apps "web" deleted from default namespace
$ kubectl get deployment,replicaset,pods
No resources found in default namespace.
```

A ReplicaSet records the Deployment as its owner (`ownerReferences`), and a Pod records its ReplicaSet in the same way. When an owner is deleted, Kubernetes automatically cleans up the resources that belong to it. If you delete only a Pod, its owner, the ReplicaSet, recreates it. To get rid of the Pods, delete the Deployment, or set the number to 0 with `kubectl scale`.

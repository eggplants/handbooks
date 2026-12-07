# Pods, ReplicaSets, and Deployments

You saw in [Basic usage](../basics/README.md) that even if you delete a Pod, the Deployment keeps the number and recreates it. But the one that recreates the Pod is not the Deployment itself. It is the ReplicaSet that the Deployment created. If you have the three layers straight, you can tell which resource is responsible for what when you update or troubleshoot.

![A Deployment owns ReplicaSets, and a ReplicaSet owns Pods. Each update creates a new ReplicaSet](../images/workload-owners.svg)

## Pod: the smallest unit that groups containers

A Pod holds one or more containers and is the smallest unit that Kubernetes runs. The containers in a Pod share the same IP address, so they can talk to each other over `localhost`. A Pod is placed on one node, so its containers also run on the same node.

Create a Pod with two containers: nginx and a helper container (a sidecar).

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
spec:
  containers:
    - name: nginx
      image: nginx:1.29
    - name: sidecar
      image: busybox:1.37
      args: [sleep, "3600"]
```

```console
$ kubectl apply -f web.yaml
pod/web created
$ kubectl get pod web
NAME   READY   STATUS    RESTARTS   AGE
web    2/2     Running   0          1s
```

`READY` is `2/2` because both containers are ready. When you call `localhost` from the `sidecar` container, you reach the nginx in the same Pod. `kubectl exec` runs a command inside a running container, and you choose the container with `-c`.

```console
$ kubectl exec web -c sidecar -- wget -qO- http://localhost | head -n 5
<!DOCTYPE html>
<html>
<head>
<title>Welcome to nginx!</title>
<style>
```

For a given role, one container per Pod is basically enough. Put in the same Pod only helper containers that are tightly coupled to the main one and must share its IP address and files.

## ReplicaSet: keep the number of Pods

A ReplicaSet keeps a specified number of Pods. It compares the number in `spec.replicas` with the number of Pods that match `spec.selector`. If there are too few, it creates Pods from `spec.template`, and if there are too many, it stops Pods.

A ReplicaSet alone can keep Pods, but it cannot handle a change to the `template`, such as a new Pod image. Even if you change a ReplicaSet's `template`, the Pods that are already running are not replaced.

## Deployment: manage updates

A Deployment manages ReplicaSets. When you change the `template`, the Deployment creates a new ReplicaSet and increases the Pods in it while decreasing the Pods in the old one. The [`kubectl rollout`: rolling updates and rollbacks](rollout.md) section explains how this replacement proceeds. The old ReplicaSet remains even when its Pods reach 0, and it is used for rollbacks.

## Following the owners

A Pod records the ReplicaSet that created it as its owner. A ReplicaSet likewise records its Deployment as its owner. The owner appears in `Controlled By` in `kubectl describe`.

```console
$ kubectl delete pod web
pod "web" deleted from default namespace
$ kubectl create deployment web --image=nginx:1.29 --replicas=3
deployment.apps/web created
$ kubectl describe pod/web-689b9bdbdd-45lk9 | grep 'Controlled By'
Controlled By:  ReplicaSet/web-689b9bdbdd
$ kubectl describe replicaset.apps/web-689b9bdbdd | grep 'Controlled By'
Controlled By:  Deployment/web
```

When you delete an owner, the resources that belong to it are deleted automatically. Deleting a ReplicaSet deletes its Pods, and deleting a Deployment deletes its ReplicaSets and Pods together. Conversely, even if you delete a Pod, its owner recreates it.

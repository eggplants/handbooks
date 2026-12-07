# What Kubernetes is

If all you do is run a single container with `docker run`, one machine is enough. Trouble starts when you want to run three copies of the same application, when the machine you run on goes down, or when you want to swap in a new version without stopping. Once you have ten machines, a human also has to remember which container is running on which machine.

Kubernetes is a container orchestration system that runs containers across multiple machines and keeps them in a state you wrote in advance. It decides where to run containers, restarts the ones that stop, and increases or decreases their number. It does not include a way to build container images. You build an image with Docker or BuildKit and put it in a registry, and Kubernetes pulls it from there and runs it.

Google open-sourced Kubernetes in 2014, and the Cloud Native Computing Foundation (CNCF) now hosts it. Development takes place at <https://github.com/kubernetes/kubernetes>. It is written in Go and licensed under the Apache License 2.0. The name comes from a Greek word meaning helmsman, and because there are eight letters between the K and the s, it is also abbreviated K8s.

## Declaring a state instead of giving commands

The center of using Kubernetes is writing down a state, not giving commands. If you write "keep three nginx containers running" and hand it over, Kubernetes checks the current state, starts containers if there are too few, and stops some if there are too many. The state you wrote and handed over is called the desired state.

![A controller compares the desired state that the user wrote with the current state and closes the difference](../images/reconcile.svg)

The desired state is stored in the Kubernetes API server. Separately, components called controllers keep comparing the stored desired state with the current state. When they differ, a controller performs the operations that close the gap. This repetition is called the reconciliation loop. A one-time command leaves the state alone if it falls apart after the command ran. The reconciliation loop keeps running, so it also restores a state that has fallen apart.

To check this, create a Deployment that runs three nginx containers, then delete one of the running Pods. A Pod is the unit in which Kubernetes runs containers, and a Deployment declares how many Pods to run and what is in them. [Setting up a cluster with k3s](k3s.md) explains how to build a cluster, so for now you only need to read the result.

```console
$ kubectl create deployment hello --image=nginx:1.29 --replicas=3
deployment.apps/hello created
$ kubectl get pods
NAME                     READY   STATUS    RESTARTS   AGE
hello-6c444d6966-8nswp   1/1     Running   0          0s
hello-6c444d6966-rmhvm   1/1     Running   0          0s
hello-6c444d6966-zwgtb   1/1     Running   0          0s
$ kubectl delete pod/hello-6c444d6966-8nswp
pod "hello-6c444d6966-8nswp" deleted from default namespace
$ kubectl get pods
NAME                     READY   STATUS    RESTARTS   AGE
hello-6c444d6966-gj27s   1/1     Running   0          2s
hello-6c444d6966-rmhvm   1/1     Running   0          2s
hello-6c444d6966-zwgtb   1/1     Running   0          2s
$ kubectl delete deployment hello
deployment.apps "hello" deleted from default namespace
```

The person who ran `kubectl delete` did nothing afterward, yet there are three Pods again. The name of the deleted Pod is not in the list, and the Pod with the short AGE is the one that the reconciliation loop created to replace it.

## The first words to learn

The first half of this book uses the following five terms repeatedly.

| Term | What it refers to |
|---|---|
| Cluster | The set of machines that Kubernetes manages |
| Node | One machine that has joined the cluster. It can be physical or virtual |
| Pod | One or more containers grouped together; the smallest unit that Kubernetes runs |
| Deployment | Declares how many of the same Pod to run, and with which image |
| Service | Lets clients reach a set of Pods under a name and an IP address that do not change |

A Pod gets a new name and a new IP address every time it is recreated. For that reason, the basic practice in Kubernetes is to refer to a Service by name instead of using a Pod's IP address directly. You create a Deployment and a Service for real in the [Basic usage](../basics/README.md) chapter.

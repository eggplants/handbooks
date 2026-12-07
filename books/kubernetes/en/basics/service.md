# `kubectl expose`: give clients a stable destination with a Service

The Pods that a Deployment runs get a new name and IP address every time they are recreated. When you want to call them from another application, writing a Pod's IP address as it is stops working the next time the Pods are replaced.

## Creating a Service

A Service is an entry point that sits in front of Pods with the same role, and its name and IP address do not change. First, prepare the Deployment that will be called.

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=2
deployment.apps/web created
$ kubectl expose deployment web --port=80
service/web exposed
$ kubectl get service web
NAME   TYPE        CLUSTER-IP      EXTERNAL-IP   PORT(S)   AGE
web    ClusterIP   10.43.136.203   <none>        80/TCP    0s
```

`kubectl expose` creates a Service that inherits the conditions the Deployment uses to select its Pods. `--port` is the port that the Service listens on. A `TYPE` of `ClusterIP` means that the Service is assigned an IP address that works only inside the cluster, and it is the type you get when you do not add `--type`. The value of `CLUSTER-IP` is the Service's IP address.

## Calling a Service by name

In addition to an IP address, a Service gets a name that is registered in the cluster's DNS. A Pod in the same namespace can call the Service by its name alone (`web`).

From a throwaway Pod, call the Service with `curl`. `-s` suppresses the progress display, and `-I` fetches only the response headers.

```console
$ kubectl run client --rm -i --restart=Never --image=curlimages/curl -- curl -sI http://web
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:08:40 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes

All commands and output from this session will be recorded in container logs, including credentials and sensitive information passed through the command prompt.
If you don't see a command prompt, try pressing enter.
pod "client" deleted from default namespace
```

Because `HTTP/1.1 200 OK` came back, you reached nginx by the Service's name. The last three lines are the two-line notice from `kubectl run --rm -i` that you saw in [`kubectl run`: run a Pod](pod.md), and the message showing that the Pod was deleted. The [DNS names for Services](../network/dns.md) section explains how DNS names work in detail.

## Which Pods a Service sends traffic to

A Service is one kind of resource, and it holds the condition (the selector) for choosing the Pods it sends traffic to. The selector matches the labels on Pods.

```console
$ kubectl get service web -o wide
NAME   TYPE        CLUSTER-IP      EXTERNAL-IP   PORT(S)   AGE   SELECTOR
web    ClusterIP   10.43.136.203   <none>        80/TCP    3s    app=web
```

`app=web` in the `SELECTOR` column is the condition. `kubectl create deployment` puts the label `app=web` on its Pods, and `kubectl expose` copied it into the selector. The IP addresses of the Pods that receive traffic are recorded in a resource called an EndpointSlice.

```console
$ kubectl get endpointslices
NAME         ADDRESSTYPE   PORTS   ENDPOINTS               AGE
kubernetes   IPv4          6443    192.168.100.11          2m25s
web-xfcw4    IPv4          80      10.42.0.25,10.42.0.26   3s
$ kubectl get pods -o wide
NAME                   READY   STATUS    RESTARTS   AGE   IP           NODE    NOMINATED NODE   READINESS GATES
web-689b9bdbdd-8nvv4   1/1     Running   0          4s    10.42.0.25   node1   <none>           <none>
web-689b9bdbdd-v7wwm   1/1     Running   0          4s    10.42.0.26   node1   <none>           <none>
```

The `ENDPOINTS` of the EndpointSlice match the `IP` of the Pods. When you change the number of Pods, the contents of the EndpointSlice follow.

```console
$ kubectl scale deployment web --replicas=3
deployment.apps/web scaled
$ kubectl get endpointslices
NAME         ADDRESSTYPE   PORTS   ENDPOINTS                          AGE
kubernetes   IPv4          6443    192.168.100.11                     2m26s
web-xfcw4    IPv4          80      10.42.0.25,10.42.0.26,10.42.0.28   4s
```

The [Labels and selectors](../manifest/labels.md) section explains how labels and selectors work, and the [Services and networking](../network/README.md) chapter explains Service types and DNS names.

## Cleaning up

Delete what you created in this chapter. A Service is a separate resource from the Deployment, so delete them separately.

```console
$ kubectl delete service web
service "web" deleted from default namespace
$ kubectl delete deployment web
deployment.apps "web" deleted from default namespace
```

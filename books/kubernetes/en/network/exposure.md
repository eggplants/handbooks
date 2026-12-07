# NodePort and LoadBalancer

A ClusterIP Service cannot be used from outside the cluster. You want to call the application running in a Pod from a browser or from a system outside the cluster. Unlike a Pod's IP address, a node's IP address is reachable from outside the cluster. NodePort and LoadBalancer use this property.

The examples in this section ran on a two-node cluster of `node1` (192.168.100.11) and `node2` (192.168.100.12).

## NodePort: accept traffic on a node's port

A Service with `type: NodePort` opens the same port on every node and forwards the traffic that arrives to the Service's destinations. By default the port number is assigned automatically from the range 30000 to 32767.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web-np
spec:
  type: NodePort
  selector:
    app: web
  ports:
    - port: 80
      targetPort: 80
      nodePort: 30080
```

If you write `nodePort`, you can fix the number. If you do not write it, one is assigned.

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=2
deployment.apps/web created
$ kubectl apply -f web-np.yaml
service/web-np created
$ kubectl get service web-np
NAME     TYPE       CLUSTER-IP    EXTERNAL-IP   PORT(S)        AGE
web-np   NodePort   10.43.26.83   <none>        80:30080/TCP   0s
```

`80:30080/TCP` in `PORT(S)` means that the Service's port 80 can be reached on port 30080 of each node. It works with the IP address of any node. Traffic that arrives at a node with no Pod is forwarded to a node that has one. To check that any node's IP address works, send requests to the two nodes from a Pod that has `curl` installed.

```console
$ kubectl run client --image=curlimages/curl -- sleep 3600
pod/client created
$ kubectl exec client -- curl -sI http://192.168.100.11:30080
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:23:16 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes
$ kubectl exec client -- curl -sI http://192.168.100.12:30080
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:23:16 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes
```

Both return `HTTP/1.1 200 OK`. To use it from outside the cluster, you must open this port in the nodes' firewalls. NodePort is limited to ports in the 30000s and requires that you know a node's IP address, so it is not suited to being the entry point that you show directly to users in production.

## LoadBalancer: create an external entry point

A Service with `type: LoadBalancer` has a load balancer outside the cluster receive the traffic. On a cloud provider's managed Kubernetes, creating the Service automatically creates a cloud load balancer, and its IP address is filled into `EXTERNAL-IP`.

In an environment without a load balancer, the `EXTERNAL-IP` of a LoadBalancer Service stays `<pending>`. k3s has a mechanism called ServiceLB that stands in for a load balancer, so LoadBalancer Services work.

```console
$ kubectl expose deployment web --name=web-lb --type=LoadBalancer --port=8000 --target-port=80
service/web-lb exposed
$ kubectl get service web-lb
NAME     TYPE           CLUSTER-IP    EXTERNAL-IP                     PORT(S)          AGE
web-lb   LoadBalancer   10.43.9.128   192.168.100.11,192.168.100.12   8000:32239/TCP   6s
```

The IP addresses of the two nodes appear in `EXTERNAL-IP`. For each LoadBalancer Service, ServiceLB creates a DaemonSet in the `kube-system` namespace and runs Pods on every node that listen on the Service's port.

```console
$ kubectl get daemonset --namespace kube-system
NAME                     DESIRED   CURRENT   READY   UP-TO-DATE   AVAILABLE   NODE SELECTOR   AGE
svclb-traefik-0468dc76   2         2         2       2            2           <none>          16m
svclb-web-lb-08a0f343    2         2         2       2            2           <none>          6s
```

`svclb-web-lb-…` is the DaemonSet for `web-lb`. `svclb-traefik-…` is the one for Traefik, which is there from the start for Ingress. A ServiceLB Pod occupies the node's port, so you cannot create two LoadBalancer Services that use the same port in one cluster. Traefik uses ports 80 and 443, so other Services cannot use those ports. That is why this example picks port 8000.

```console
$ kubectl exec client -- curl -sI http://192.168.100.12:8000
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:23:22 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes
```

The Service's port is reachable at the IP address in `EXTERNAL-IP`. When you do not want to create a load balancer for every Service, keep the Services as `ClusterIP` and gather the entry point in one place with an Ingress, as in [Ingress: expose an application over HTTP](ingress.md).

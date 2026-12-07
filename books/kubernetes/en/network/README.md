# Services and networking

A Pod gets a new IP address every time it is recreated. A Service is an entry point, placed in front of Pods, whose name and IP address do not change. Traffic that reaches a Service is distributed to one of the Pods that match its selector.

Kubernetes networking rests on two premises. One is that every Pod in the cluster has a unique IP address and can talk to all the other Pods without address translation. The other is that you use a Service as the entry point instead of a Pod's IP address.

![As the Service type goes up, each step adds another entry point to the path](../images/service-types.svg)

A Service's `type` is mainly one of three (there is also `ExternalName`, which returns an external DNS name). `ClusterIP`, the default, is reachable only from inside the cluster. `NodePort` forwards traffic that arrives at a fixed port on every node to the ClusterIP. `LoadBalancer`, in addition to NodePort, makes the Service reachable from a load balancer outside the cluster. `NodePort` includes the functions of `ClusterIP`, and `LoadBalancer` includes the functions of `NodePort`.

## The Service manifest

A Service selects the Pods to send traffic to with `selector`, and you write the mapping between the port it accepts and the Pod's port in `ports`.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  selector:
    app: web
  ports:
    - port: 8080
      targetPort: 80
```

| Key | Meaning |
|---|---|
| `selector` | The labels that select the destination Pods |
| `ports[].port` | The port the Service accepts |
| `ports[].targetPort` | The port on the destination Pod. If omitted, it is the same as `port` |
| `ports[].protocol` | `TCP` (default), `UDP`, `SCTP` |
| `type` | `ClusterIP` (default), `NodePort`, `LoadBalancer`, `ExternalName` |

If `port` and `targetPort` differ, you can separate the Service's port from the application's port. nginx listens on port 80, and the Service accepts traffic on port 8080.

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=2
deployment.apps/web created
$ kubectl apply -f web-svc.yaml
service/web created
$ kubectl describe service web
Name:                     web
Namespace:                default
Labels:                   <none>
Annotations:              <none>
Selector:                 app=web
Type:                     ClusterIP
IP Family Policy:         SingleStack
IP Families:              IPv4
IP:                       10.43.205.58
IPs:                      10.43.205.58
Port:                     <unset>  8080/TCP
TargetPort:               80/TCP
Endpoints:                10.42.0.126:80,10.42.0.127:80
Session Affinity:         None
Internal Traffic Policy:  Cluster
Events:                   <none>
```

`Endpoints` lists the IP addresses and ports (`IP:targetPort`) of the destination Pods. When the number of Pods changes or a Pod stops being ready, this list follows.

## A ClusterIP does not answer ping

A ClusterIP is a virtual IP address that is not assigned to any network interface. kube-proxy on each node (the built-in kube-proxy in k3s) implements the Service by installing rules on the node that rewrite traffic addressed to the ClusterIP to a Pod's IP address. These rules apply to TCP and UDP ports, and ICMP `ping` does not match them.

```console
$ kubectl run pinger --rm -i --restart=Never --image=busybox:1.37 -- sh -c 'sleep 2; ping -c 2 -W 1 10.43.205.58'
All commands and output from this session will be recorded in container logs, including credentials and sensitive information passed through the command prompt.
If you don't see a command prompt, try pressing enter.
PING 10.43.205.58 (10.43.205.58): 56 data bytes

--- 10.43.205.58 ping statistics ---
2 packets transmitted, 0 packets received, 100% packet loss
pod "pinger" deleted from default namespace
pod default/pinger terminated (Error)
```

That `ping` does not get through is not evidence that the Service is broken. To check, send an HTTP request to the Service's port with `curl`.

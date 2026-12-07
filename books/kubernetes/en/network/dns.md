# DNS names for Services

When you recreate a Service, its IP address (ClusterIP) changes to a different value. You want to write a name, not an IP address, in an application's configuration. A Kubernetes cluster includes a DNS server, and when you create a Service, its name is registered automatically. In k3s, CoreDNS plays this role.

## The form of the DNS name

A Service's DNS name has the form `service-name.namespace.svc.cluster.local`. If you create a Service named `web` in the `default` namespace, you can look it up as `web.default.svc.cluster.local`.

From a Pod in the same namespace, `web` alone is enough. From another namespace, you add the namespace, as in `web.dev`. This short name resolves because the Pod's `/etc/resolv.conf` lists the DNS server and the search domains. To check, run a Pod that has `curl` installed.

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=2
deployment.apps/web created
$ kubectl expose deployment web --port=8080 --target-port=80
service/web exposed
$ kubectl run client --image=curlimages/curl -- sleep 3600
pod/client created
$ kubectl exec client -- cat /etc/resolv.conf
search default.svc.cluster.local svc.cluster.local cluster.local
nameserver 10.43.0.10
options ndots:5
```

`nameserver` is the IP address of the cluster's DNS (CoreDNS), which is the `CLUSTER-IP` of the Service named `kube-dns` in the `kube-system` namespace.

```console
$ kubectl get service kube-dns --namespace kube-system
NAME       TYPE        CLUSTER-IP   EXTERNAL-IP   PORT(S)                  AGE
kube-dns   ClusterIP   10.43.0.10   <none>        53/UDP,53/TCP,9153/TCP   15m
```

The three `search` entries are the search domains. When the resolver looks up a name that contains no dot (`.`), such as `web`, it appends the search domains in order and tries each one. It returns the answer when `web.default.svc.cluster.local` is found. `options ndots:5` is a setting that says that, when a name has fewer than 5 dots, the names with the search domains appended are looked up first.

To look up a name without the search domains, write the full form with a trailing dot. When you look up the Service's name with `nslookup`, the ClusterIP is returned.

```console
$ kubectl exec client -- nslookup web.default.svc.cluster.local.
Server:		10.43.0.10
Address:	10.43.0.10:53


Name:	web.default.svc.cluster.local
Address: 10.43.7.113
$ kubectl get service web
NAME   TYPE        CLUSTER-IP    EXTERNAL-IP   PORT(S)    AGE
web    ClusterIP   10.43.7.113   <none>        8080/TCP   2s
```

`Address` matches the ClusterIP of `web`.

Because of `ndots:5`, even a name outside the cluster such as `example.com`, which has only one dot, is first looked up with each search domain appended, and only after all of those fail is the actual name looked up. In an application that looks up external names often, these extra queries can cause slowness. If you put a dot at the end of the name (`example.com.`), it is looked up without the search domains.

## Headless Services: return the Pods' IP addresses

A Service with `spec.clusterIP: None` is called a headless Service. It has no ClusterIP, and when you look up its name, it returns the IP addresses of all the destination Pods instead of a ClusterIP. You use it when the client has to choose a Pod itself, or when you call the Pods of a StatefulSet individually.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web-headless
spec:
  clusterIP: None
  selector:
    app: web
  ports:
    - port: 80
```

```console
$ kubectl apply -f headless.yaml
service/web-headless created
$ kubectl exec client -- nslookup web-headless.default.svc.cluster.local.
Server:		10.43.0.10
Address:	10.43.0.10:53


Name:	web-headless.default.svc.cluster.local
Address: 10.42.0.130
Name:	web-headless.default.svc.cluster.local
Address: 10.42.0.129
$ kubectl get pods -l app=web -o wide
NAME                   READY   STATUS    RESTARTS   AGE   IP            NODE    NOMINATED NODE   READINESS GATES
web-689b9bdbdd-4l26m   1/1     Running   0          2s    10.42.0.129   node1   <none>           <none>
web-689b9bdbdd-8n66p   1/1     Running   0          2s    10.42.0.130   node1   <none>           <none>
```

`nslookup` returns the IP addresses of the two Pods. A Service that has a ClusterIP returns a single IP address. You used the combination of a headless Service and a StatefulSet in [StatefulSet: keep names and storage stable](../workloads/statefulset.md).

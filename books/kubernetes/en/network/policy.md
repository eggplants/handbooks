# NetworkPolicy: restrict traffic between Pods

By default, every Pod in the cluster can reach every other Pod. A database Pod needs to be reachable only from the application Pods. A NetworkPolicy narrows down a state in which anyone can reach it.

## By default, everything gets through

Create a `web` Pod and two Pods that send traffic. Give `allowed` the label `role=client`. Do not give one to `denied`.

```console
$ kubectl create deployment web --image=nginx:1.29
deployment.apps/web created
$ kubectl expose deployment web --port=80
service/web exposed
$ kubectl run allowed --image=curlimages/curl --labels=role=client -- sleep 3600
pod/allowed created
$ kubectl run denied --image=curlimages/curl -- sleep 3600
pod/denied created
$ kubectl exec allowed -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://web
200
$ kubectl exec denied -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://web
200
```

`-m 3` is a setting that gives up after 3 seconds. Both return 200.

## Writing who is allowed

A NetworkPolicy selects the Pods to protect with `podSelector` and writes the traffic they may receive in `ingress`. Once a Pod is covered by a NetworkPolicy, it can no longer receive traffic that is not written there. The following NetworkPolicy lets Pods with `app=web` receive traffic on port 80 only from Pods that have the label `role=client`.

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: web-allow-client
spec:
  podSelector:
    matchLabels:
      app: web
  policyTypes:
    - Ingress
  ingress:
    - from:
        - podSelector:
            matchLabels:
              role: client
      ports:
        - protocol: TCP
          port: 80
```

```console
$ kubectl apply -f allow-client.yaml
networkpolicy.networking.k8s.io/web-allow-client created
$ kubectl exec allowed -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://web
200
$ kubectl exec denied -- curl -sS -m 3 -o /dev/null -w '%{http_code}\n' http://web
curl: (7) Failed to connect to web:80 after 0 ms: Could not connect to server
000
command terminated with exit code 7
```

`allowed` still gets through as before. `denied` was refused the connection.

What you write in a NetworkPolicy's `ports` is the destination Pod's port (the Service's `targetPort`). The traffic is checked against the NetworkPolicy rules after it has been rewritten from the Service's IP address and port to the Pod's IP address and port, so the Service's `port` is not used.

In `from`, besides `podSelector`, you can write `namespaceSelector` (select by namespace) and `ipBlock` (select by IP address range). If you add `Egress` to `policyTypes`, you can restrict outgoing traffic from the Pod too. Restricting outgoing traffic also blocks DNS queries, so add traffic to the DNS server to the allowed list.

## If the network plugin does not support it, a NetworkPolicy is not enforced

A NetworkPolicy only stores rules in the cluster. Actually blocking traffic is the job of the network plugin. If the plugin does not support NetworkPolicy, creating one does nothing. k3s uses flannel for the Pod network, but flannel alone cannot enforce NetworkPolicy. So k3s builds in the NetworkPolicy controller of kube-router.

## Blocking all traffic

`podSelector: {}` selects all the Pods in the namespace. If you write no `ingress`, nothing is allowed, so you can block all the traffic that reaches the Pods of the namespace. The safe way to build is to start from here and allow only the traffic you need.

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
spec:
  podSelector: {}
  policyTypes:
    - Ingress
```

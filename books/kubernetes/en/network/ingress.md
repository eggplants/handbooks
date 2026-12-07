# Ingress: expose an application over HTTP

When you have 10 web applications, creating a LoadBalancer Service for each one needs 10 load balancers and 10 IP addresses. If you route by host name or path, it is enough to receive the HTTP requests in one place and route them from there. An Ingress is the resource where you write those routing rules.

## Ingress and Ingress controllers

An Ingress only holds rules. It does not do the work of receiving and routing traffic. An Ingress controller does that. The controller reads the Ingress rules and turns them into its own configuration. k3s installs Traefik as the Ingress controller from the start.

```console
$ kubectl get ingressclass
NAME                CONTROLLER                      PARAMETERS   AGE
traefik (default)   traefik.io/ingress-controller   <none>       60m
$ kubectl get service traefik --namespace kube-system
NAME      TYPE           CLUSTER-IP      EXTERNAL-IP      PORT(S)                      AGE
traefik   LoadBalancer   10.43.183.111   192.168.100.11   80:30952/TCP,443:31111/TCP   60m
```

An Ingress specifies which controller handles it with `ingressClassName`. The IngressClass `traefik` is marked `(default)`, so if you omit it, Traefik handles the Ingress. The Traefik Service is a LoadBalancer and listens on ports 80 and 443 of the nodes.

## Routing by host name

Create an Ingress that sends requests for `web.example.com` to the `web` Service.

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web
spec:
  ingressClassName: traefik
  rules:
    - host: web.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: web
                port:
                  number: 80
```

| Key | Meaning |
|---|---|
| `host` | The host name to route. If omitted, all host names |
| `path` and `pathType` | The condition on the path. `Prefix` is a prefix match and `Exact` is an exact match |
| `backend.service` | The name and port of the destination Service |

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=2
deployment.apps/web created
$ kubectl expose deployment web --port=80
service/web exposed
$ kubectl apply -f web-ingress.yaml
ingress.networking.k8s.io/web created
$ kubectl get ingress
NAME   CLASS     HOSTS             ADDRESS          PORTS   AGE
web    traefik   web.example.com   192.168.100.11   80      3s
```

`ADDRESS` shows the IP address of the node on which Traefik is receiving traffic. Traefik looks at the `Host` header of each request and sends only the requests that match a rule to the destination. Try sending a request to Traefik with the rule's host name in the `Host` header. Call the Traefik Service from a Pod inside the cluster.

```console
$ kubectl run client --image=curlimages/curl -- sleep 3600
pod/client created
$ kubectl exec client -- curl -sI -H 'Host: web.example.com' http://traefik.kube-system
HTTP/1.1 200 OK
Accept-Ranges: bytes
Content-Length: 896
Content-Type: text/html
Date: Mon, 07 Dec 2026 02:07:36 GMT
Etag: "69d4ec68-380"
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Server: nginx/1.29.8
$ kubectl exec client -- curl -s -H 'Host: other.example.com' http://traefik.kube-system
404 page not found
```

The request for `web.example.com`, which matches the rule, reaches nginx, and a 200 is returned. For `other.example.com`, which does not match, Traefik returns `404 page not found`. From outside the cluster, if you point `web.example.com` at a node's IP address in DNS, requests reach it the same way.

## Routing by path

Under one host name, you can route to different Services by path. Send `/api/` to the `api` Service and everything else to the `web` Service. Set up the `api` Pod to return different content for the `/api/` path.

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: multi
spec:
  rules:
    - host: shop.example.com
      http:
        paths:
          - path: /api/
            pathType: Prefix
            backend:
              service:
                name: api
                port:
                  number: 80
          - path: /
            pathType: Prefix
            backend:
              service:
                name: web
                port:
                  number: 80
```

```console
$ kubectl create deployment api --image=nginx:1.29
deployment.apps/api created
$ kubectl expose deployment api --port=80
service/api exposed
$ kubectl get pods -l app=web -o name | xargs -I{} kubectl exec {} -- sh -c 'echo "this is web" > /usr/share/nginx/html/index.html'
$ kubectl exec deployment/api -- sh -c 'mkdir -p /usr/share/nginx/html/api && echo "this is api" > /usr/share/nginx/html/api/index.html'
$ kubectl apply -f multi-ingress.yaml
ingress.networking.k8s.io/multi created
$ kubectl exec client -- curl -s -H 'Host: shop.example.com' http://traefik.kube-system/api/
this is api
$ kubectl exec client -- curl -s -H 'Host: shop.example.com' http://traefik.kube-system/
this is web
```

Requests for `/api/` reached the `api` Pod, and requests for `/` reached the `web` Pod. When a path matches several rules, the longer path takes priority. Traefik passes the matched path to the destination as it is. The setting that strips part of the path before passing it on is an extension specific to each Ingress controller, and in Traefik you use a Middleware.

## TLS

To receive HTTPS, write in `spec.tls` the name of a Secret that holds the certificate and key, and the host name. [Secret: pass secret values](../config/secret.md) explains Secrets.

```yaml
spec:
  tls:
    - hosts:
        - web.example.com
      secretName: web-tls
```

## Gateway API

The Gateway API is a specification created after Ingress. It separates the entry point for traffic (the Gateway) and the routing rules (such as HTTPRoute) into different resources, so that people with different roles can manage them separately. k3s installs the Gateway API CRDs (CustomResourceDefinition, the mechanism for adding resource kinds) from the start.

```console
$ kubectl get crd | grep gateway.networking.k8s.io | head -n 3
backendtlspolicies.gateway.networking.k8s.io   Namespaced   v1(storage)           2026-12-07T01:06:35Z
gatewayclasses.gateway.networking.k8s.io       Cluster      v1(storage),v1beta1   2026-12-07T01:06:35Z
gateways.gateway.networking.k8s.io             Namespaced   v1(storage),v1beta1   2026-12-07T01:06:35Z
$ kubectl get gatewayclass
No resources found
```

The CRDs exist, but there is no GatewayClass. To use the Gateway API, you enable a controller that supports it and create a GatewayClass. The Traefik in k3s supports the Gateway API, but it is disabled by default.

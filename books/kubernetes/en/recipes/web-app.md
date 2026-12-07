# Publishing a web app

You want to put a small website built with nginx in the cluster and make it viewable over HTTP at the host name `shop.example.com`. You combine the parts that have appeared so far, in order: the page content goes in a ConfigMap, a Deployment runs it, and a Service and an Ingress publish it.

## Writing the manifests

Write all the resources you need in one file, separated by `---`.

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: shop
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: shop-content
  namespace: shop
data:
  index.html: |
    <h1>Welcome to the shop</h1>
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: shop
  namespace: shop
spec:
  replicas: 2
  selector:
    matchLabels:
      app: shop
  template:
    metadata:
      labels:
        app: shop
    spec:
      containers:
        - name: nginx
          image: nginx:1.29
          ports:
            - containerPort: 80
          readinessProbe:
            httpGet:
              path: /
              port: 80
          resources:
            requests:
              cpu: 50m
              memory: 32Mi
            limits:
              memory: 64Mi
          volumeMounts:
            - name: content
              mountPath: /usr/share/nginx/html
      volumes:
        - name: content
          configMap:
            name: shop-content
---
apiVersion: v1
kind: Service
metadata:
  name: shop
  namespace: shop
spec:
  selector:
    app: shop
  ports:
    - port: 80
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: shop
  namespace: shop
spec:
  rules:
    - host: shop.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: shop
                port:
                  number: 80
```

| Resource | Role |
|---|---|
| Namespace | Groups related things by namespace ([Namespaces](../manifest/namespaces.md)) |
| ConfigMap | The contents of the page to serve ([ConfigMap: keep configuration outside the Pod](../config/configmap.md)) |
| Deployment | Runs two nginx Pods. A `readinessProbe` makes only the Pods that are ready into destinations ([`startupProbe` / `readinessProbe` / `livenessProbe`: report startup and readiness](../workloads/probes.md)). `resources` sets the requested amounts of CPU and memory (`requests`) and the memory limit (`limits`) |
| Service | The entry point in front of the Pods ([Services and networking](../network/README.md)) |
| Ingress | Routes to the Service by host name ([Ingress: expose an application over HTTP](../network/ingress.md)) |

## Applying the manifests

```console
$ kubectl apply -f shop.yaml
namespace/shop created
configmap/shop-content created
deployment.apps/shop created
service/shop created
ingress.networking.k8s.io/shop created
$ kubectl get all,ingress,configmap --namespace shop
NAME                      READY   STATUS    RESTARTS   AGE
pod/shop-696bcf5f-58rgw   1/1     Running   0          1s
pod/shop-696bcf5f-txp7m   1/1     Running   0          1s

NAME           TYPE        CLUSTER-IP     EXTERNAL-IP   PORT(S)   AGE
service/shop   ClusterIP   10.43.160.62   <none>        80/TCP    1s

NAME                   READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/shop   2/2     2            2           1s

NAME                            DESIRED   CURRENT   READY   AGE
replicaset.apps/shop-696bcf5f   2         2         2       1s

NAME                             CLASS     HOSTS              ADDRESS          PORTS   AGE
ingress.networking.k8s.io/shop   traefik   shop.example.com   192.168.100.11   80      1s

NAME                         DATA   AGE
configmap/kube-root-ca.crt   1      1s
configmap/shop-content       1      1s
```

## Checking the result

`shop.example.com` is a host name that cannot be resolved, so send the request to Traefik's Service (`traefik.kube-system`) with a `Host` header. If the header matches the Ingress's `host`, the request reaches the `shop` Service. Send it from a Pod inside the cluster.

```console
$ kubectl run client --image=curlimages/curl -- sleep 3600
pod/client created
$ kubectl exec client -- curl -s -H 'Host: shop.example.com' http://traefik.kube-system
<h1>Welcome to the shop</h1>
```

The HTML written in the ConfigMap came back.

## Updating the page

Change the page's contents. When you rewrite the ConfigMap and apply it, the mounted file is updated after a while. To check right away, restart the Deployment.

```console
$ sed -i 's/Welcome to the shop/Welcome to the new shop/' shop.yaml
$ kubectl diff -f shop.yaml | grep '^[-+] '
-    <h1>Welcome to the shop</h1>
+    <h1>Welcome to the new shop</h1>
$ kubectl apply -f shop.yaml
namespace/shop unchanged
configmap/shop-content configured
deployment.apps/shop unchanged
service/shop unchanged
ingress.networking.k8s.io/shop unchanged
$ kubectl rollout restart deployment/shop --namespace shop
deployment.apps/shop restarted
$ kubectl exec client -- curl -s -H 'Host: shop.example.com' http://traefik.kube-system
<h1>Welcome to the new shop</h1>
```

`kubectl diff` showed only the parts that change. `kubectl rollout restart` replaces the Pods. When you check after the replacement finishes, the new contents come back.

## Cleaning up

What you created with a manifest can be deleted with the same manifest.

```console
$ kubectl delete -f shop.yaml
namespace "shop" deleted
configmap "shop-content" deleted from shop namespace
deployment.apps "shop" deleted from shop namespace
service "shop" deleted from shop namespace
ingress.networking.k8s.io "shop" deleted from shop namespace
```

# Cannot reach a Service

The Pod is `Running`, and `READY` is `1/1`. Still, when you call the Service by name, there is no response. When neither the Pod nor the Service looks wrong, examine the joint between the Service and the Pod. Check these five points.

1. Is the Pod `Ready`?
2. Does the Service's destination list (the EndpointSlice) contain the Pod's IP address?
3. Does the Service's `targetPort` match the port that the container listens on?
4. Does DNS resolve the name? ([DNS names for Services](../network/dns.md))
5. Is a NetworkPolicy blocking the traffic? ([NetworkPolicy: restrict traffic between Pods](../network/policy.md))

## When the EndpointSlice is empty

A Service sends traffic only to the `Ready` Pods that match its `selector`. If it finds no destinations, the Service's traffic goes nowhere. Create a Service whose `selector` has a typo.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  selector:
    app: wbe
  ports:
    - port: 80
      targetPort: 80
```

```console
$ kubectl create deployment web --image=nginx:1.29
deployment.apps/web created
$ kubectl apply -f web-svc.yaml
service/web created
$ kubectl run client --image=curlimages/curl -- sleep 3600
pod/client created
$ kubectl exec client -- curl -sS -m 3 http://web
curl: (28) Connection timed out after 3001 milliseconds
command terminated with exit code 28
```

There was no response, and the request timed out after 3 seconds. Looking at the EndpointSlice, the destinations are empty.

```console
$ kubectl get endpointslices -l kubernetes.io/service-name=web
NAME        ADDRESSTYPE   PORTS     ENDPOINTS   AGE
web-xj69r   IPv4          <unset>   <unset>     5s
$ kubectl describe service web | grep -E 'Selector|Endpoints'
Selector:                 app=wbe
Endpoints:
```

`ENDPOINTS` is `<unset>` because there are no destinations. The Service's `Selector` is `app=wbe`, and the Pod's label is `app=web`. Compare the Pod's labels with the Service's `selector`.

```console
$ kubectl get pods --show-labels
NAME                   READY   STATUS    RESTARTS   AGE   LABELS
client                 1/1     Running   0          5s    run=client
web-689b9bdbdd-jbncj   1/1     Running   0          5s    app=web,pod-template-hash=689b9bdbdd
$ kubectl patch service web -p '{"spec":{"selector":{"app":"web"}}}'
service/web patched
$ kubectl get endpointslices -l kubernetes.io/service-name=web
NAME        ADDRESSTYPE   PORTS   ENDPOINTS     AGE
web-xj69r   IPv4          80      10.42.0.163   9s
$ kubectl exec client -- curl -sI -m 3 http://web
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:33:12 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes
```

After you fix the `selector`, the EndpointSlice holds the Pod's IP address, and the traffic got through. When a Pod is not `Ready`, its IP address remains in the EndpointSlice, but `ready` becomes `false`, and traffic is not delivered. In `Endpoints` in `kubectl describe service`, only `Ready` Pods appear.

## When `targetPort` is wrong

Even if the Pod is in the EndpointSlice, traffic does not arrive if `targetPort` differs from the port that the container listens on. Change to a Service with `targetPort` set to 8080. nginx listens on port 80.

```console
$ kubectl patch service web -p '{"spec":{"ports":[{"port":80,"targetPort":8080}]}}'
service/web patched
$ kubectl get endpointslices -l kubernetes.io/service-name=web
NAME        ADDRESSTYPE   PORTS   ENDPOINTS     AGE
web-xj69r   IPv4          8080    10.42.0.163   14s
$ kubectl exec client -- curl -sS -m 3 http://web
curl: (7) Failed to connect to web:80 after 0 ms: Could not connect to server
command terminated with exit code 7
```

The EndpointSlice holds the Pod's IP address, but the port is `8080`, and nothing in the Pod is listening on that port. Check the port that the Service looks at and the port that the container actually listens on separately. If you call the Pod directly from inside it, you can tell whether the container side is working.

```console
$ kubectl exec deployment/web -- curl -sI http://localhost:80
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:33:17 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes
```

`localhost:80` responds. The container is listening on port 80. Either match the Service's `targetPort` to 80, or change the container to listen on 8080, and the two line up. Here, fix the Service without changing the container.

```console
$ kubectl patch service web -p '{"spec":{"ports":[{"port":80,"targetPort":80}]}}'
service/web patched
$ kubectl exec client -- curl -sI -m 3 http://web
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:33:22 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes
```

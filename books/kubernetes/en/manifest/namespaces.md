# Namespaces

When several teams, or several environments such as development and production, share one cluster, resource names collide. Accidents also happen, such as deleting someone else's `web` because you took it for your own `web`. A namespace is a mechanism for logically dividing the resources in a cluster. Many resources, such as Pods, Services, and Deployments, belong to exactly one namespace, and resources of the same kind cannot have duplicate names within one namespace.

## Namespaces that exist from the start

A cluster has four namespaces from the start.

```console
$ kubectl get namespaces
NAME              STATUS   AGE
default           Active   3m36s
kube-node-lease   Active   3m36s
kube-public       Active   3m36s
kube-system       Active   3m36s
```

| Namespace | Purpose |
|---|---|
| `default` | Used when you do not specify a namespace |
| `kube-system` | Holds the components that Kubernetes and k3s run for themselves (DNS, Ingress, metrics-server, and so on) |
| `kube-public` | Reserved for information that everyone can read, including clients that are not authenticated |
| `kube-node-lease` | Holds the Leases that nodes use to signal that they are alive |

## `-n` / `--namespace`: specify a namespace

By default, `kubectl` operations act on `default`. To use another namespace, pass its name to `-n`. You create a namespace with `kubectl create namespace`.

```console
$ kubectl create namespace dev
namespace/dev created
$ kubectl create namespace staging
namespace/staging created
```

Create Deployments with the same name in two namespaces.

```console
$ kubectl create deployment web --image=nginx:1.29 -n dev
deployment.apps/web created
$ kubectl create deployment web --image=nginx:1.29 -n staging
deployment.apps/web created
$ kubectl get pods -n dev
NAME                   READY   STATUS    RESTARTS   AGE
web-689b9bdbdd-wj7bg   1/1     Running   0          1s
$ kubectl get pods
No resources found in default namespace.
```

The list with `-n dev` shows the Pods in `dev`. The list without it looks at the Pods in `default`, so nothing appears. To see all the namespaces together, add `-A` (`--all-namespaces`).

```console
$ kubectl get pods -A --no-headers | grep web
dev           web-689b9bdbdd-wj7bg                      1/1   Running     0               1s
staging       web-689b9bdbdd-f9swf                      1/1   Running     0               1s
```

In a manifest, you can write the namespace in `metadata.namespace`. If the namespace in the manifest differs from the one you pass with `-n`, you get an error. This prevents the accident of creating something in a different namespace by mistake.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
  namespace: dev
spec:
  containers:
    - name: nginx
      image: nginx:1.29
```

```console
$ kubectl apply -f web-pod.yaml -n staging
error: the namespace from the provided object "dev" does not match the namespace "staging". You must pass '--namespace=dev' to perform this operation.
$ kubectl apply -f web-pod.yaml
pod/web created
```

## Calling across namespaces

You can call a Service by its name alone only from Pods in the same namespace. You call a Service in another namespace in the form `service-name.namespace`. Create a Service in `dev` and call it from a Pod in `default`.

```console
$ kubectl expose deployment web --port=80 -n dev
service/web exposed
$ kubectl run client --rm -i --restart=Never --image=curlimages/curl -- curl -sSI http://web
All commands and output from this session will be recorded in container logs, including credentials and sensitive information passed through the command prompt.
If you don't see a command prompt, try pressing enter.
curl: (6) Could not resolve host: web
pod "client" deleted from default namespace
pod default/client terminated (Error)
$ kubectl run client --rm -i --restart=Never --image=curlimages/curl -- curl -sI http://web.dev
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:09:58 GMT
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

With `web` alone, the name cannot be resolved, because there is no Service called `web` in `default`. `web.dev` reaches it. A namespace is a unit that separates names. It does not separate networks (the [Access control](../rbac/README.md) chapter explains how to separate permissions). By default, Pods in other namespaces can reach it too. [NetworkPolicy: restrict traffic between Pods](../network/policy.md) explains how to restrict traffic between Pods.

## Changing the default namespace

If adding `-n dev` every time is a nuisance, change the default namespace of the context you are using.

```console
$ kubectl config set-context --current --namespace=dev
Context "default" modified.
$ kubectl get pods
NAME                   READY   STATUS    RESTARTS   AGE
web                    1/1     Running   0          6s
web-689b9bdbdd-wj7bg   1/1     Running   0          7s
```

This setting is saved in the kubeconfig, so it also takes effect the next time you run `kubectl`. The [`kubectl config`: kubeconfig and contexts](kubeconfig.md) section explains contexts. If you forget that you changed the default namespace, you end up operating on the wrong namespace, so check the current namespace from time to time.

```console
$ kubectl config view --minify --output 'jsonpath={..namespace}'
dev
```

## Deleting a namespace

When you delete a namespace, all the resources in it are deleted too. `dev` is now the default namespace, so switch back to `default` first and then delete it.

```console
$ kubectl config set-context --current --namespace=default
Context "default" modified.
$ kubectl delete namespace dev staging
namespace "dev" deleted
namespace "staging" deleted
$ kubectl get namespaces
NAME              STATUS   AGE
default           Active   3m54s
kube-node-lease   Active   3m54s
kube-public       Active   3m54s
kube-system       Active   3m54s
```

Some resources do not belong to any namespace. Nodes, namespaces themselves, and PersistentVolumes are examples. They are not created in any namespace, and `-n` is ignored for them. You can check whether a resource belongs to a namespace in the `NAMESPACED` column of `kubectl api-resources`. See [`kubectl explain` / `kubectl api-resources`: look up how to write a manifest](explain.md).

# ConfigMap: keep configuration outside the Pod

A ConfigMap is a resource that stores key-value pairs. The values are strings, and the total size of one ConfigMap is at most 1 MiB. It is not a place for large files or confidential values.

## Creating a ConfigMap

With `kubectl create configmap`, you can create one by passing values on the command line.

```console
$ kubectl create configmap app-config --from-literal=LOG_LEVEL=debug --from-literal=GREETING=hello
configmap/app-config created
$ kubectl get configmap app-config -o yaml
apiVersion: v1
data:
  GREETING: hello
  LOG_LEVEL: debug
kind: ConfigMap
metadata:
  creationTimestamp: "2026-12-07T01:25:33Z"
  name: app-config
  namespace: default
  resourceVersion: "6266"
  uid: c411f211-6131-4a39-b518-7d15cac14fa1
```

To create one from a file, use `--from-file`. The file's name becomes the key, and the file's contents become the value.

```console
$ echo '<h1>hello from ConfigMap</h1>' > index.html
$ kubectl create configmap web-content --from-file=index.html
configmap/web-content created
$ kubectl describe configmap web-content
Name:         web-content
Namespace:    default
Labels:       <none>
Annotations:  <none>

Data
====
index.html:
----
<h1>hello from ConfigMap</h1>



BinaryData
====

Events:  <none>
```

To split every line of a file written in the `KEY=VALUE` form into keys and values, use `--from-env-file`. In a manifest, you list the keys and values under `data`.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  LOG_LEVEL: debug
  GREETING: hello
```

## Passing values as environment variables

To turn all the keys of a ConfigMap into environment variables, write `configMapRef` under `envFrom`. To turn only some keys into environment variables with different names, use `valueFrom.configMapKeyRef` under `env`.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: env-pod
spec:
  restartPolicy: Never
  containers:
    - name: app
      image: busybox:1.37
      command: [sh, -c, "env | sort | grep -E '^(LOG_LEVEL|MESSAGE)='"]
      envFrom:
        - configMapRef:
            name: app-config
      env:
        - name: MESSAGE
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: GREETING
```

```console
$ kubectl apply -f env-pod.yaml
pod/env-pod created
$ kubectl logs env-pod
LOG_LEVEL=debug
MESSAGE=hello
```

`LOG_LEVEL` was passed from `envFrom` under the key's own name. `MESSAGE` is the value of the `GREETING` key, passed under a different name.

## Passing values as files

If you list a ConfigMap under `volumes` and mount it in the container, the keys become files. Pass the `index.html` that nginx serves from a ConfigMap.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
spec:
  containers:
    - name: nginx
      image: nginx:1.29
      volumeMounts:
        - name: content
          mountPath: /usr/share/nginx/html
  volumes:
    - name: content
      configMap:
        name: web-content
```

```console
$ kubectl apply -f web-pod.yaml
pod/web created
$ kubectl exec web -- ls -l /usr/share/nginx/html
total 0
lrwxrwxrwx 1 root root 17 Dec  7 01:25 index.html -> ..data/index.html
$ kubectl exec web -- curl -s http://localhost
<h1>hello from ConfigMap</h1>
```

The mounted directory holds the `web-content` key `index.html` as a file. The file is a symbolic link to the real file inside the `..data` directory, and when the kubelet updates it, it swaps this link. The original contents of the mount destination directory are hidden. When you want to place only some files, specify `subPath` in `volumeMounts` and mount just one file.

## When you change a ConfigMap

When you rewrite a ConfigMap, what happens to the values already passed to the Pod? It differs between environment variables and files. After the rewrite, wait about 90 seconds for the kubelet to apply it, and then read the file again.

```console
$ kubectl patch configmap web-content -p '{"data":{"index.html":"<h1>updated</h1>\n"}}'
configmap/web-content patched
$ kubectl patch configmap app-config -p '{"data":{"LOG_LEVEL":"info"}}'
configmap/app-config patched
$ kubectl exec web -- cat /usr/share/nginx/html/index.html
<h1>updated</h1>
```

A file mounted through a volume changes to the new value after a while. The kubelet checks ConfigMaps periodically, so it can take up to around a minute for the change to apply. Environment variables are fixed when the container starts, so they do not change. They keep the old value until you recreate the Pod. A file mounted with `subPath` is not updated either.

```console
$ kubectl delete pod env-pod
pod "env-pod" deleted from default namespace
$ kubectl apply -f env-pod.yaml
pod/env-pod created
$ kubectl logs env-pod
LOG_LEVEL=info
MESSAGE=hello
```

After the Pod was recreated, the environment variable changed to `info`. To tell an application that reads its configuration from environment variables that the ConfigMap changed, replace the Pods with `kubectl rollout restart` if they belong to a Deployment.

## `immutable`: make it unchangeable

If you write `immutable: true`, the ConfigMap's `data` can no longer be changed afterward. This prevents a mistaken change from spreading to every Pod. When you want to change it, create a new one with a new name.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config-v1
immutable: true
data:
  LOG_LEVEL: debug
```

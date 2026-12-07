# `kubectl run`: run a Pod

`kubectl run` creates one Pod from an image that you specify. You use it in a way similar to `docker run`.

## Running one Pod

Create a Pod named `web` from the nginx image.

```console
$ kubectl run web --image=nginx:1.29
pod/web created
```

Right after you create it, the Pod is pulling the image and starting the container, so `STATUS` can be `ContainerCreating`. Wait a little until it becomes `Running`.

```console
$ kubectl get pod web
NAME   READY   STATUS    RESTARTS   AGE
web    1/1     Running   0          0s
```

`1/1` in `READY` means that one container is ready out of the one container in the Pod. To see the IP address and the node, add `-o wide`.

```console
$ kubectl get pod web -o wide
NAME   READY   STATUS    RESTARTS   AGE   IP           NODE    NOMINATED NODE   READINESS GATES
web    1/1     Running   0          0s    10.42.0.15   node1   <none>           <none>
```

This IP address is reachable only from inside the cluster. [NodePort and LoadBalancer](../network/exposure.md) and [Ingress: expose an application over HTTP](../network/ingress.md) explain how to make a Pod reachable from outside the cluster.

## `--rm` / `-i`: run a command in a throwaway Pod

When you investigate something, you want to create a Pod, run one command, and delete the Pod when the command finishes. With `--rm`, the Pod is deleted when the container exits. `-i` connects standard input, and `--restart=Never` stops Kubernetes from restarting a container that has exited. Everything after `--` is the command that runs in the container.

```console
$ kubectl run tmp --rm -i --restart=Never --image=busybox:1.37 -- sh -c 'sleep 2; echo hello'
All commands and output from this session will be recorded in container logs, including credentials and sensitive information passed through the command prompt.
If you don't see a command prompt, try pressing enter.
hello
pod "tmp" deleted from default namespace
```

The first two lines are a message that `kubectl` prints when you use `-i`. `hello` is the container's output. The last line, `pod "tmp" deleted`, shows that `--rm` deleted the Pod. With a command that ends immediately, such as a bare `echo hello`, the container can finish before `kubectl` attaches to it, which can produce a warning or duplicated output. That is why `sleep 2` is included here. The [`kubectl exec` / `kubectl port-forward`: get into a running Pod](../debug/exec.md) section covers how to open a shell in a Pod (`kubectl run -it --rm ... -- sh`).

## `--env` / `--port` / `--labels`: add settings

You set environment variables with `--env`, the port that the container listens on with `--port`, and labels with `--labels`. Before you actually create anything, you can see as YAML what Pod you would get, with `--dry-run=client -o yaml`. `--dry-run=client` creates nothing in the cluster and prints the result that `kubectl` assembled internally.

```console
$ kubectl run web2 --image=nginx:1.29 --port=80 --env=LANG=ja_JP.UTF-8 --labels=app=web \
  --dry-run=client -o yaml
apiVersion: v1
kind: Pod
metadata:
  labels:
    app: web
  name: web2
spec:
  containers:
  - env:
    - name: LANG
      value: ja_JP.UTF-8
    image: nginx:1.29
    name: web2
    ports:
    - containerPort: 80
    resources: {}
  dnsPolicy: ClusterFirst
  restartPolicy: Always
status: {}
```

The YAML it prints is a Pod manifest as it stands. `--port` only records the port that the container listens on in `containerPort`. It does not open the port or expose it to the outside. The [Declaring state with manifests](../manifest/README.md) chapter explains how to read a manifest.

## A Pod you create directly does not come back when it disappears

Try deleting the Pod.

```console
$ kubectl delete pod web
pod "web" deleted from default namespace
$ kubectl get pods
No resources found in default namespace.
```

The `web` you created first stays deleted, and no other Pod is created in its place. This is because a Pod created with `kubectl run` has no mechanism that maintains its number. When you want a Pod to be recreated after it disappears, create it through a Deployment, as in the next section, [`kubectl create deployment` / `kubectl scale`: maintain the number of Pods](deployment.md).

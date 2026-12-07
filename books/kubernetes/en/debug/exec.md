# `kubectl exec` / `kubectl port-forward`: get into a running Pod

When the logs and the state do not reveal the cause, you want to read a configuration file or run a command inside the container. Or you want to connect from a browser or `curl` on your own machine to a Pod that is reachable only inside the cluster.

## `kubectl exec`: run a command in a container

`kubectl exec POD -- COMMAND` runs the command in the container and returns the output. Everything after `--` runs in the container.

```console
$ kubectl create deployment web --image=nginx:1.29
deployment.apps/web created
$ kubectl exec deployment/web -- nginx -v
nginx version: nginx/1.29.8
$ kubectl exec deployment/web -- cat /etc/nginx/conf.d/default.conf | head -n 8
server {
    listen       80;
    listen  [::]:80;
    server_name  localhost;

    #access_log  /var/log/nginx/host.access.log  main;

    location / {
```

If you specify a Deployment, as in `deployment/web`, one of its Pods is chosen. For a Pod with several containers, choose the container with `-c`.

To get a shell, add `-i` (connect standard input) and `-t` (allocate a terminal) and start the shell.

```console
$ kubectl exec -it deployment/web -- sh
```

A shell prompt appears, and you can keep typing commands inside the container. Leave the shell with `exit`. Changes to the container's own file system are lost when the container restarts (files on volumes remain). Use it only for investigation, and make configuration changes in the manifest.

## `kubectl cp`: copy files in and out

`kubectl cp` copies files between a Pod and your local machine. You write the Pod-side path in the form `POD:PATH`. The container needs `tar`.

```console
$ kubectl cp web-689b9bdbdd-cgqlx:/etc/nginx/nginx.conf ./nginx.conf
tar: Removing leading `/' from member names
$ head -n 4 nginx.conf

user  nginx;
worker_processes  auto;
```

Unlike `kubectl exec`, `kubectl cp` does not accept a Deployment specification such as `deployment/web`. Look up the Pod's name and specify it.

## `kubectl port-forward`: forward a local port to a Pod

`kubectl port-forward` forwards traffic that arrives at a local port to a port on a Pod. You can reach a Pod without creating a Service or an Ingress, which is convenient for development and investigation. You write it in the form `LOCAL-PORT:POD-PORT`.

```console
$ kubectl port-forward deployment/web 8888:80
Forwarding from 127.0.0.1:8888 -> 80
Forwarding from [::1]:8888 -> 80
$ curl -sI http://localhost:8888
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:30:03 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes
```

`kubectl port-forward` is a command that stays running and keeps forwarding until you stop it. If you connect to the local port from another terminal, you reach nginx in the Pod. Stop it with Ctrl+C. You can also specify `pod/POD` and `service/SERVICE`, but even with `service/`, the destination is fixed to one of the Service's destination Pods, and there is no load balancing.

By default, the forwarding listens only on your local machine (`127.0.0.1` and `::1`). To accept connections from other machines too, add `--address 0.0.0.0`.

## `kubectl proxy`: call the API with your kubeconfig's permissions

`kubectl proxy` starts a proxy to the API server on a local port. The proxy adds `kubectl`'s credentials, so with `curl` you can call the API without specifying authentication.

```console
$ kubectl proxy --port=8001
Starting to serve on 127.0.0.1:8001
$ curl -s http://localhost:8001/version | head -n 4
{
  "major": "1",
  "minor": "37",
  "emulationMajor": "1",
```

The proxy can be used by anyone on your local machine, so be careful when you use it on a shared machine.

# `kubectl debug`: add a container for investigation

An image that contains only the bare minimum has no shell, no `ps`, and no `curl`. If you try to get in with `kubectl exec`, you are told that the command is not found. For security, an image sometimes leaves out the tools for investigation as well.

## You cannot get into a container with no shell using `kubectl exec`

Create a Pod from the `pause` image, which has no shell.

```console
$ kubectl run nosh --image=registry.k8s.io/pause:3.10
pod/nosh created
$ kubectl exec nosh -- sh
error: Internal error occurred: Internal error occurred: error executing command in container: failed to exec in container: failed to start exec "226c8a0278e87ccf60163392851d78fe2b810f0fcec775492dc06ada16c47122": OCI runtime exec failed: exec failed: unable to start container process: exec: "sh": executable file not found in $PATH
```

It fails with an error saying that `sh` was not found.

## Adding a temporary container

`kubectl debug` adds an ephemeral container to a running Pod. An ephemeral container is a container that you add to a running Pod for investigation, and you can add it without restarting the Pod or changing the original containers. Specify an image that contains tools (here, busybox) and pass the name of the container you want to investigate to `--target`. The ephemeral container then shares the PID namespace (the Linux process ID space) with the target container, and `ps` shows the other container's processes. You can read its files from `/proc/1/root`.

```console
$ kubectl debug nosh --image=busybox:1.37 --target=nosh --container=debugger -- sh -c 'ps; echo; ls /proc/1/root'
Targeting container "nosh". If you don't see processes from this container it may be because the container runtime doesn't support this feature.
$ kubectl logs nosh -c debugger
PID   USER     TIME  COMMAND
    1 65535     0:00 /pause
   13 root      0:00 sh -c ps; echo; ls /proc/1/root
   19 root      0:00 ps

dev
etc
pause
proc
sys
var
```

`ps` shows the `/pause` process of the original container as PID 1. `/proc/1/root` is that process's root file system, and `ls` shows the contents of the original container.

Here, a command was run once and its output was read from the logs. To get in with a shell, add `-i` and `-t`.

```console
$ kubectl debug -it nosh --image=busybox:1.37 --target=nosh -- sh
```

Once you add an ephemeral container, you cannot remove it from the Pod. It remains until the Pod is recreated.

## `--copy-to`: copy the Pod, change it, and investigate

When you want to investigate a Pod that does not start, make a copy with a different command. `--copy-to` sets the name of the copy, `--container` chooses the container to replace, and `--image` and the command change its contents.

```console
$ kubectl debug nosh --copy-to=nosh-debug --container=nosh --image=busybox:1.37 -- sleep 3600
$ kubectl exec nosh-debug -- ps
PID   USER     TIME  COMMAND
    1 65535     0:00 /pause
    7 root      0:00 sleep 3600
   13 root      0:00 ps
```

You can investigate in a Pod with a different name without touching the original Pod. `--copy-to` makes the containers in the copy share one process namespace, so PID 1 in `ps` is the Pod's `/pause`. Apart from the command and image, the original Pod's settings carry over to the copy. When you are done investigating, delete the copy.

```console
$ kubectl delete pod nosh-debug
pod "nosh-debug" deleted from default namespace
```

## Investigating a node

`kubectl debug node/NODE` runs a Pod on that node with the node's file system mounted at `/host`. You can examine the node's files without logging in to the node.

```console
$ kubectl debug node/node1 -it --image=busybox:1.37
```

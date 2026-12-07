# `ImagePullBackOff` and `CrashLoopBackOff`

Both describe a state of repeating "fail, wait, then try again". The wait grows each time the failures continue. `ImagePullBackOff` means that the image cannot be pulled, and `CrashLoopBackOff` means that the container starts and exits right away.

## `ImagePullBackOff`: the image cannot be pulled

Create a Pod with an image whose tag does not exist.

```console
$ kubectl run broken --image=nginx:no-such-tag
pod/broken created
$ kubectl get pod broken
NAME     READY   STATUS         RESTARTS   AGE
broken   0/1     ErrImagePull   0          11s
$ kubectl describe pod broken | sed -n '/^Events:/,$p'
Events:
  Type     Reason     Age   From               Message
  ----     ------     ----  ----               -------
  Normal   Scheduled  10s   default-scheduler  Successfully assigned default/broken to node1
  Normal   Pulling    10s   kubelet            spec.containers{broken}: Pulling image "nginx:no-such-tag"
  Warning  Failed     9s    kubelet            spec.containers{broken}: Failed to pull image "nginx:no-such-tag": rpc error: code = NotFound desc = failed to pull and unpack image "docker.io/library/nginx:no-such-tag": failed to resolve reference "docker.io/library/nginx:no-such-tag": docker.io/library/nginx:no-such-tag: not found
  Warning  Failed     9s    kubelet            spec.containers{broken}: Error: ErrImagePull
  Normal   BackOff    8s    kubelet            spec.containers{broken}: Back-off pulling image "nginx:no-such-tag"
  Warning  Failed     8s    kubelet            spec.containers{broken}: Error: ImagePullBackOff
```

It first becomes `ErrImagePull` (the pull failed) and then `ImagePullBackOff` (waiting before it retries). The `Failed to pull image` line in `Events` contains the error that the registry returned. `not found` in this example means that the tag does not exist.

The causes of a failed image pull are as follows.

| Error | Cause | What to do |
|---|---|---|
| `not found` | A wrong image name or tag | Check the name and tag in the registry |
| `unauthorized`, `pull access denied` | There are no credentials for a private registry | Specify a Secret with the credentials in `imagePullSecrets` ([Secret: pass secret values](../config/secret.md)) |
| `no such host`, `i/o timeout` | The node cannot reach the registry | Check the node's DNS, network, and proxy |
| `toomanyrequests` | The registry limits the number of pulls | Pull with authentication. Use a mirror |

## `CrashLoopBackOff`: the container exits right after it starts

Run a container that prints an error and exits right after it starts.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: crash
spec:
  containers:
    - name: app
      image: busybox:1.37
      args: [sh, -c, "echo starting; echo 'fatal: cannot open /etc/app.conf' >&2; exit 1"]
```

```console
$ kubectl apply -f crash.yaml
pod/crash created
$ kubectl get pod crash
NAME    READY   STATUS             RESTARTS      AGE
crash   0/1     CrashLoopBackOff   4 (70s ago)   2m41s
```

`RESTARTS` is increasing, and `STATUS` is `CrashLoopBackOff`. Right after a restart, it can show `Error`, and it changes to `CrashLoopBackOff` once the wait before the next restart has grown. Each time the container starts and exits, the kubelet restarts it, but the wait before the restart grows to 10 seconds, 20 seconds, 40 seconds, up to a maximum of 5 minutes. If the container runs for 10 minutes in a row, the wait goes back to the beginning.

The reason the container exited is in the logs and the exit code, not in the events. If you add `--previous` (`-p`) to `kubectl logs`, you can read the output of the container that exited just before. You use it while the container is waiting to restart (for example, when `CrashLoopBackOff` is shown).

```console
$ kubectl logs crash --previous
starting
fatal: cannot open /etc/app.conf
```

The error message shows that the container could not open a configuration file. The exit code is in `Last State` in `kubectl describe`.

```console
$ kubectl describe pod crash | grep -A6 'Last State'
    Last State:     Terminated
      Reason:       Error
      Exit Code:    1
      Started:      Mon, 07 Dec 2026 11:00:04 +0900
      Finished:     Mon, 07 Dec 2026 11:00:04 +0900
    Ready:          False
    Restart Count:  4
```

A guide to exit codes follows.

| Exit code | Meaning |
|---|---|
| 0 | Exited normally (if the Pod's `restartPolicy` is `Always`, it is restarted) |
| 1 | An application error |
| 126, 127 | Reported by the shell: the command cannot be run, or was not found |
| 128 | The container could not be started (`StartError`, for example when the command is not found) |
| 137 | Terminated by signal 9 (`SIGKILL`). It is also the value when the memory limit is exceeded ([`resources`: allocate CPU and memory](../workloads/resources.md)) |
| 143 | Terminated by signal 15 (`SIGTERM`). The normal way a container ends when a Pod is stopped |

When the command inside the container cannot be found, the container also cannot start and exits.

```console
$ kubectl run nocmd --image=busybox:1.37 --restart=Never --command -- no-such-command
pod/nocmd created
$ kubectl get pod nocmd
NAME    READY   STATUS       RESTARTS   AGE
nocmd   0/1     StartError   0          6s
$ kubectl describe pod nocmd | grep -E 'Reason:|Message:|Exit Code'
      Reason:       StartError
      Message:      failed to create containerd task: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: exec: "no-such-command": executable file not found in $PATH
      Exit Code:    128
```

This example uses `--restart=Never`, so the restarts do not repeat and it does not become `CrashLoopBackOff`. With a `restartPolicy` of `Always`, it becomes `CrashLoopBackOff`.

To investigate a container that does not start, use `kubectl debug --copy-to` to make a copy with the command replaced by `sleep`. Then you can get inside and run commands by hand ([`kubectl debug`: add a container for investigation](../debug/debug.md)).

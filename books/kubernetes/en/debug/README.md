# Investigation tools

A Pod does not run. Responses are slow. A mysterious error appears in the logs. When you look for the cause, you do not need to go straight into the container. Looking first at the state, the events, and the logs often finds the cause.

| What you want to know | What to use |
|---|---|
| The state of a resource, and what happened to it | `kubectl get`, `kubectl describe`, `kubectl events` |
| The application's output | `kubectl logs` |
| What is going on inside a container | `kubectl exec`, `kubectl cp` |
| Connecting to a Pod from your machine | `kubectl port-forward` |
| Calling the API server from your machine | `kubectl proxy` |
| Investigating a container that has no shell | `kubectl debug` |

`get`, `describe`, `events`, and `logs` do not change resources. Start the investigation with them. The [`kubectl get` / `kubectl describe` / `kubectl logs`: inspect the state](../basics/inspect.md) section explains `kubectl get` and `kubectl describe`.

## `kubectl events`: see what happened in time order

Events are records of what happened to resources. The reason a Pod does not start, and the reason the scheduler could not place a Pod, are kept here. By default, events disappear after one hour. `kubectl events` lists the events in a namespace in time order. With `--types=Warning`, you can narrow it to warnings. Create a Pod with an image that does not exist to produce a warning.

```console
$ kubectl run broken --image=nginx:no-such-tag
pod/broken created
$ kubectl events --types=Warning
LAST SEEN   TYPE      REASON   OBJECT       MESSAGE
7s          Warning   Failed   Pod/broken   Failed to pull image "nginx:no-such-tag": rpc error: code = NotFound desc = failed to pull and unpack image "docker.io/library/nginx:no-such-tag": failed to resolve reference "docker.io/library/nginx:no-such-tag": docker.io/library/nginx:no-such-tag: not found
7s          Warning   Failed   Pod/broken   Error: ErrImagePull
7s          Warning   Failed   Pod/broken   Error: ImagePullBackOff
```

With `--for`, only the events of a specific resource are shown.

```console
$ kubectl events --for pod/broken
LAST SEEN   TYPE      REASON      OBJECT       MESSAGE
8s          Normal    Pulling     Pod/broken   Pulling image "nginx:no-such-tag"
8s          Normal    Scheduled   Pod/broken   Successfully assigned default/broken to node1
7s          Warning   Failed      Pod/broken   Failed to pull image "nginx:no-such-tag": rpc error: code = NotFound desc = failed to pull and unpack image "docker.io/library/nginx:no-such-tag": failed to resolve reference "docker.io/library/nginx:no-such-tag": docker.io/library/nginx:no-such-tag: not found
7s          Warning   Failed      Pod/broken   Error: ErrImagePull
7s          Normal    BackOff     Pod/broken   Back-off pulling image "nginx:no-such-tag"
7s          Warning   Failed      Pod/broken   Error: ImagePullBackOff
```

With `-w` (`--watch`), you can keep watching for new events.

## Choosing options for `kubectl logs`

`kubectl logs` accepts several options besides the Pod's name.

| Option | Content |
|---|---|
| `-c CONTAINER` | Choose a container in the Pod. With `--all-containers`, all of them |
| `-p` (`--previous`) | The log of the container before it restarted. You use it to investigate the cause of a crash |
| `-f` | Keep watching for new output |
| `--since=10m` / `--tail=20` | Narrow by period or number of lines |
| `--timestamps` | Add a timestamp to each line |
| `-l LABEL` | Combine the logs of all the Pods that match the label. With `--prefix`, each line gets the Pod's name |
| `deploy/NAME` | One of the Pods of a Deployment |

Read the logs of several Pods together by label.

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=2
deployment.apps/web created
$ kubectl logs -l app=web --prefix --tail=1
[pod/web-689b9bdbdd-m2n4n/nginx] 2026/12/07 01:29:54 [notice] 1#1: start worker process 36
[pod/web-689b9bdbdd-rl6dc/nginx] 2026/12/07 01:29:54 [notice] 1#1: start worker process 36
```

What `kubectl logs` can read is the logs that remain on the node. When a Pod is deleted, its logs are deleted too. To keep them for a long time, you need a mechanism that collects the logs and sends them outside the cluster.

# `startupProbe` / `readinessProbe` / `livenessProbe`: report startup and readiness

A container's process running is not the same as the application being able to accept requests. Right after startup, the application may still be loading its configuration or caches. After running for a while, the process may remain but lock up and stop responding. Kubernetes regards a container as running at the moment it starts, so you have it check the application's state with probes.

## The three probes

A probe is a check that the kubelet runs against a container at regular intervals. What Kubernetes does depends on the result of the check.

| Probe | What happens on failure |
|---|---|
| `readinessProbe` | Removes the Pod from the Service's destinations. Does not restart the container |
| `livenessProbe` | Restarts the container |
| `startupProbe` | If the failures continue, restarts the container |

`readinessProbe` checks whether the container is ready. When it succeeds, the Pod joins the Service's destinations. You use it so that an application that takes a long time to start does not receive requests before it is ready. During an update too, a new Pod that is not ready does not count toward the number of available Pods, so the old Pods are not stopped.

`livenessProbe` checks whether the container keeps running properly. A process that has locked up and stopped responding can only be restarted.

`startupProbe` keeps `livenessProbe` from restarting an application that takes a long time to start while it is still starting. You set the grace period until startup finishes as the product of the `startupProbe`'s `failureThreshold` and `periodSeconds`.

## Check methods and parameters

Choose one of the following check methods.

| Method | Success condition |
|---|---|
| `httpGet` | An HTTP request returns a status code from 200 up to but not including 400 |
| `tcpSocket` | A connection to the specified port succeeds |
| `exec` | A command run inside the container exits with status 0 |
| `grpc` | A gRPC health check succeeds |

You set the timing of the checks for each probe with the following parameters.

| Key | Meaning | Default |
|---|---|---|
| `initialDelaySeconds` | Seconds from the container's start to the first check | 0 |
| `periodSeconds` | Seconds between checks | 10 |
| `timeoutSeconds` | Seconds to wait for a check | 1 |
| `successThreshold` | The number of consecutive successes needed to count as success after a failure | 1 |
| `failureThreshold` | The number of consecutive failures needed to count as failure | 3 |

## `readinessProbe`: keep a Pod out of the Service until it is ready

Create a Pod with a `readinessProbe` that treats the Pod as ready if the file `/tmp/ready` exists.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: ready-demo
  labels:
    app: ready-demo
spec:
  containers:
    - name: app
      image: nginx:1.29
      readinessProbe:
        exec:
          command: [cat, /tmp/ready]
        periodSeconds: 2
```

```console
$ kubectl apply -f ready.yaml
pod/ready-demo created
$ kubectl get pod ready-demo
NAME         READY   STATUS    RESTARTS   AGE
ready-demo   0/1     Running   0          6s
```

The container is `Running`, but `READY` is `0/1`. The reason the probe failed appears in `Events` in `kubectl describe`.

```console
$ kubectl describe pod ready-demo | grep -E 'Readiness|Unhealthy'
    Readiness:      exec [cat /tmp/ready] delay=0s timeout=1s period=2s successThreshold=1 failureThreshold=3
  Warning  Unhealthy  1s (x4 over 5s)  kubelet            spec.containers{app}: Readiness probe failed: cat: /tmp/ready: No such file or directory
```

Once you create the file, the next check succeeds and the Pod becomes ready.

```console
$ kubectl exec ready-demo -- touch /tmp/ready
$ kubectl get pod ready-demo
NAME         READY   STATUS    RESTARTS   AGE
ready-demo   1/1     Running   0          11s
```

While the `readinessProbe` is failing, this Pod is not included in the Service's destinations. `Endpoints` in `kubectl describe service` is empty.

## `livenessProbe`: restart a container that stopped working

The container in the next Pod creates `/tmp/healthy`, waits 10 seconds, deletes the file, and then sleeps. The `livenessProbe` checks `/tmp/healthy`, so it starts failing after 10 seconds, and the container is restarted. To keep the wait short instead of waiting for the container to terminate gracefully, `terminationGracePeriodSeconds` is set to 1 second.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: live-demo
spec:
  terminationGracePeriodSeconds: 1
  containers:
    - name: app
      image: busybox:1.37
      args: [sh, -c, "touch /tmp/healthy; sleep 10; rm -f /tmp/healthy; sleep 600"]
      livenessProbe:
        exec:
          command: [cat, /tmp/healthy]
        initialDelaySeconds: 3
        periodSeconds: 3
        failureThreshold: 2
```

```console
$ kubectl apply -f live.yaml
pod/live-demo created
$ kubectl get pod live-demo
NAME        READY   STATUS    RESTARTS      AGE
live-demo   1/1     Running   1 (13s ago)   30s
$ kubectl describe pod live-demo | sed -n '/^Events:/,$p'
Events:
  Type     Reason     Age                From               Message
  ----     ------     ----               ----               -------
  Normal   Scheduled  30s                default-scheduler  Successfully assigned default/live-demo to node1
  Warning  Unhealthy  15s (x2 over 18s)  kubelet            spec.containers{app}: Liveness probe failed: cat: can't open '/tmp/healthy': No such file or directory
  Normal   Killing    15s                kubelet            spec.containers{app}: Container app failed liveness probe, will be restarted
  Normal   Pulled     13s (x2 over 30s)  kubelet            spec.containers{app}: Container image "busybox:1.37" already present on machine and can be accessed by the pod
  Normal   Created    13s (x2 over 30s)  kubelet            spec.containers{app}: Container created
  Normal   Started    13s (x2 over 30s)  kubelet            spec.containers{app}: Container started
```

`RESTARTS` is 1 or more. `Events` lists that the probe failed and that the container was restarted because of it. What a `livenessProbe` restarts is the container, and the Pod is not recreated. The Pod's IP address does not change either.

## `startupProbe`: protect a slow-starting container

If you give an application that takes one minute to start only a `livenessProbe`, the default settings count it as failed after 30 seconds (every 10 seconds, three times), so it is restarted in the middle of startup. You can avoid this by setting `initialDelaySeconds` to 60 seconds or more, but then, during those seconds, you also cannot detect that the application stopped working after it started. With a `startupProbe`, you allow a wide grace period only during startup, and after startup you can check with a `livenessProbe` at short intervals.

```yaml
startupProbe:
  httpGet:
    path: /healthz
    port: 8080
  periodSeconds: 5
  failureThreshold: 30
livenessProbe:
  httpGet:
    path: /healthz
    port: 8080
  periodSeconds: 5
```

With this configuration, Kubernetes waits for startup for at most 5 seconds × 30 times = 150 seconds until the `startupProbe` succeeds. The `livenessProbe` and `readinessProbe` do not run until it succeeds. After it succeeds, the `startupProbe` stops running, and the `livenessProbe` checks every 5 seconds.

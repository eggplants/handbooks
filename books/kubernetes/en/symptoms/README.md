# Finding a cause by symptom

From the `STATUS` and `READY` columns of `kubectl get pods`, you can tell whether a Pod has not started yet, has crashed after starting, or is running but unreachable. Once you know which stage it is in, you know where to look first.

![Decide where to look first for each Pod symptom](../images/symptoms-flow.svg)

| Symptom | Common causes | Look at first |
|---|---|---|
| `Pending` | No node can take the Pod. The requested volume does not exist | `Events` in `kubectl describe pod` |
| Stuck in `ContainerCreating` | A ConfigMap or Secret does not exist. A volume cannot be mounted | `Events` in `kubectl describe pod` |
| `ImagePullBackOff`, `ErrImagePull` | A wrong image name or tag. Registry authentication | `Events` in `kubectl describe pod` |
| `CrashLoopBackOff` | The container exits right after it starts | `kubectl logs --previous` |
| `OOMKilled` | The memory limit was exceeded | `Last State` in `kubectl describe pod`, and `kubectl logs --previous` |
| `Running` but `READY` is `0/1` | A `readinessProbe` is failing | `Events` in `kubectl describe pod`, and `Endpoints` in `kubectl describe service` |
| `Running` and `READY` is `1/1`, but it is unreachable | A wrong Service selector or port | `Endpoints` in `kubectl describe service`, `kubectl get endpointslices` |

For symptoms that occur before startup (`Pending`, `ContainerCreating`, `ImagePullBackOff`), the cause is often written in `Events` in `kubectl describe pod`. For symptoms where the container crashes after it starts, read the exit code and the logs, not `Events`.

The next three sections each cause a problem for real and then trace its cause: `Pending` and `ContainerCreating`, `ImagePullBackOff` and `CrashLoopBackOff`, and a Service that cannot be reached. `OOMKilled` is caused in [`resources`: allocate CPU and memory](../workloads/resources.md), and the symptom of `READY` being `0/1` is caused in [`startupProbe` / `readinessProbe` / `livenessProbe`: report startup and readiness](../workloads/probes.md).

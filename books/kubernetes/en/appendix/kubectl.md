# `kubectl` command cheat sheet

## Commands

The commands are arranged by purpose (this differs from the categories in `kubectl --help`). The pages linked in parentheses explain how to use each command in detail.

| Category | Command | Content |
|---|---|---|
| Basics | `kubectl run` | Creates one Pod ([`kubectl run`: run a Pod](../basics/pod.md)) |
| | `kubectl create` | Creates resources from a file or arguments. `create deployment`, `create job`, `create configmap`, and so on |
| | `kubectl expose` | Creates a Service from a Deployment or Pod ([`kubectl expose`: give clients a stable destination with a Service](../basics/service.md)) |
| | `kubectl set` | Changes part of a resource, such as the image (`set image`) |
| Inspecting | `kubectl get` | Prints a list of resources, or one resource ([`-o` / `-l` / `--sort-by`: shape the output](../manifest/output.md)) |
| | `kubectl describe` | Prints a resource's details and events |
| | `kubectl explain` | Shows the definition of a field ([`kubectl explain` / `kubectl api-resources`: look up how to write a manifest](../manifest/explain.md)) |
| | `kubectl api-resources` | Lists the resource kinds that are available |
| | `kubectl logs` | Reads a container's logs |
| | `kubectl events` | Lists events in time order ([Investigation tools](../debug/README.md)) |
| | `kubectl top` | CPU and memory usage of nodes and Pods ([`kubectl autoscale`: add Pods as the load grows](../scheduling/autoscale.md)) |
| Applying | `kubectl apply` | Applies a manifest ([`kubectl apply` / `kubectl diff`: apply the declared state](../manifest/apply.md)) |
| | `kubectl diff` | Shows the difference that applying would make |
| | `kubectl delete` | Deletes resources |
| | `kubectl edit` / `kubectl patch` / `kubectl replace` | Rewrite a cluster resource directly |
| | `kubectl label` / `kubectl annotate` | Add labels and annotations ([Labels and selectors](../manifest/labels.md)) |
| | `kubectl kustomize` | Builds manifests with Kustomize ([Kustomize: bases and overlays](../kustomize/README.md)). You apply them with `apply -k` |
| Updating | `kubectl rollout` | Update status, history, and rollback ([`kubectl rollout`: rolling updates and rollbacks](../workloads/rollout.md)) |
| | `kubectl scale` / `kubectl autoscale` | Change the number of Pods, either by hand or automatically |
| Nodes | `kubectl cordon` / `kubectl uncordon` / `kubectl drain` | Maintain a node ([`kubectl cordon` / `kubectl drain`: maintain a node](../scheduling/drain.md)) |
| | `kubectl taint` | Adds a taint to a node |
| Debugging | `kubectl exec` | Runs a command in a container ([`kubectl exec` / `kubectl port-forward`: get into a running Pod](../debug/exec.md)) |
| | `kubectl port-forward` | Forwards a local port to a Pod |
| | `kubectl cp` | Copies files |
| | `kubectl debug` | Adds a container for investigation ([`kubectl debug`: add a container for investigation](../debug/debug.md)) |
| | `kubectl proxy` | Starts a proxy to the API server |
| | `kubectl wait` | Waits until a condition is met |
| Permissions | `kubectl auth can-i` / `kubectl auth whoami` | Check permissions and who you are ([`kubectl auth can-i`: check permissions](../rbac/can-i.md)) |
| Configuration | `kubectl config` | Operates on the kubeconfig ([`kubectl config`: kubeconfig and contexts](../manifest/kubeconfig.md)) |
| | `kubectl kuberc` | Preferences for how `kubectl` behaves |
| | `kubectl completion` | Prints shell completion scripts |
| Other | `kubectl version` / `kubectl cluster-info` | Show the version and the connection target |

## Commonly used options

`-n`, `--context`, and `--kubeconfig` work with every command. Which of the other options work depends on the command.

| Option | Content |
|---|---|
| `-n`, `--namespace` | Specifies the namespace |
| `-A`, `--all-namespaces` | Targets all namespaces (`kubectl get` and others) |
| `-f` | Specifies a manifest file, directory, or URL |
| `-o` | Specifies the output format (`yaml`, `json`, `wide`, `name`, `jsonpath=…`) |
| `-l`, `--selector` | Narrows by label |
| `--context`, `--kubeconfig` | Switch the connection target per command |
| `--dry-run=client`, `--dry-run=server` | Check the result without actually changing anything |
| `-w`, `--watch` | Keeps watching for changes (`kubectl get`) |

## Resource short names

These are commonly used short names, as shown in `SHORTNAMES` in `kubectl api-resources`.

| Short name | Resource |
|---|---|
| `po` | pods |
| `deploy` | deployments |
| `rs` | replicasets |
| `ds` | daemonsets |
| `sts` | statefulsets |
| `cj` | cronjobs |
| `svc` | services |
| `ing` | ingresses |
| `netpol` | networkpolicies |
| `cm` | configmaps |
| `pvc` | persistentvolumeclaims |
| `pv` | persistentvolumes |
| `sc` | storageclasses |
| `sa` | serviceaccounts |
| `hpa` | horizontalpodautoscalers |
| `pdb` | poddisruptionbudgets |
| `ns` | namespaces |
| `no` | nodes |
| `ep` | endpoints |
| `ev` | events |
| `crd` | customresourcedefinitions |

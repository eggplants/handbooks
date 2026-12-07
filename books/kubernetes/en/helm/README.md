# What Helm is

To run an application on Kubernetes, you need many manifests: a Deployment, a Service, a ConfigMap, an Ingress. To use an application that someone else made, you obtain the whole set and rewrite the values in it to suit your environment. When you upgrade the version, you check the differences and repeat the rewriting.

Helm is a package manager for Kubernetes. It bundles a set of manifests into a package called a chart, turns them into templates that accept values, and lets you distribute them. It is developed at <https://github.com/helm/helm>, written in Go, and licensed under the Apache License 2.0, and it is a CNCF project.

![Pass values to a chart and install it into the cluster as a release](../images/helm-flow.svg)

Helm has three terms.

| Term | Meaning |
|---|---|
| Chart | A package that bundles Kubernetes manifest templates and default values |
| Release | A chart installed into a cluster. You can install the same chart any number of times under different names |
| Repository | A place that holds charts. An HTTP server or an OCI registry |

`helm install` passes values to a chart, generates manifests, applies them to the cluster, and records the result as a release. `helm upgrade` updates a release with a new chart or new values, and the revision number increases with each update. `helm rollback` goes back to a previous revision.

Helm stores release records as Secrets in the namespace where it installed the release. The Traefik that k3s installs from the start is also a Helm release.

```console
$ kubectl get secrets --namespace kube-system -l owner=helm
NAME                                    TYPE                 DATA   AGE
sh.helm.release.v1.gateway-api-crd.v1   helm.sh/release.v1   1      27m
sh.helm.release.v1.traefik-crd.v1       helm.sh/release.v1   1      27m
sh.helm.release.v1.traefik.v1           helm.sh/release.v1   1      27m
```

`sh.helm.release.v1.RELEASE-NAME.vNUMBER` is the record for each revision of a release. This book uses Helm 4.3.2.

## What changed from Helm 3

Helm 4 can use Helm 3 charts as they are. What changed is the `helm` command and its internals.

| What changed | Content |
|---|---|
| Server-side apply | New releases are installed with server-side apply by default. Upgrades and rollbacks carry over the apply method of the previous release (you can specify it with `--server-side`) |
| `--wait` | You can choose how to wait: `watcher` (watches the state of resources with kstatus), `hookOnly`, or `legacy`. Without `--wait`, the mode is `hookOnly` (waits only for hooks to complete), and with `--wait` alone it becomes `watcher` |
| `--atomic` | Renamed to `--rollback-on-failure`. `--atomic` still works, with a deprecation warning |
| `--force` | Renamed to `--force-replace` |
| Plugins | A new format that runs on WebAssembly was added |
| OCI | You can install a chart by digest, in the form `oci://…@sha256:…` |

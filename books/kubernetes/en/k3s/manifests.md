# Automatic manifest deployment and HelmChart

You do not want to run, by hand, the steps that install the same application every time you create a cluster. A k3s server applies the manifests in a fixed directory automatically, at startup and whenever a file changes. This mechanism is also how k3s installs the components that it ships with.

## `/var/lib/rancher/k3s/server/manifests`

Files that you put in `/var/lib/rancher/k3s/server/manifests` on the server node are applied to the cluster in the same way as with `kubectl apply`. The manifests for the k3s components are there from the start.

```console
$ sudo ls /var/lib/rancher/k3s/server/manifests
ccm.yaml
coredns.yaml
gateway-api-crd.yaml
local-storage.yaml
metrics-server
rolebindings.yaml
runtimes.yaml
traefik.yaml
```

`coredns.yaml`, `traefik.yaml`, `local-storage.yaml`, and `metrics-server` are manifests for the components that k3s installs. k3s rewrites all the files, including the others, every time it starts, so do not edit them by hand. If a component you want to change is installed as a Helm chart (such as Traefik), use `HelmChartConfig`, which is explained later. Stop the other components with `--disable` and replace them with your own manifests.

You can put your own manifests here too. You can write several resources in one file, separated by `---`. The file's name becomes the name of an `AddOn` resource, so use only lowercase alphanumeric characters and hyphens.

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: auto
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: greeting
  namespace: auto
data:
  message: hello from the manifests directory
```

```console
$ sudo tee /var/lib/rancher/k3s/server/manifests/greeting.yaml < greeting.yaml > /dev/null
$ kubectl get configmap greeting --namespace auto
NAME       DATA   AGE
greeting   1      2s
$ kubectl get addons --namespace kube-system -o name | grep -E 'greeting|coredns|traefik'
addon.k3s.cattle.io/coredns
addon.k3s.cattle.io/greeting
addon.k3s.cattle.io/traefik
```

Just by putting the file there, you got the ConfigMap. It can take from a few seconds to several tens of seconds between putting the file there and its being applied. The files in the directory are tracked as `AddOn`s in the `kube-system` namespace. Errors in applying appear in `kubectl describe addon` and in the events of `kube-system`.

Even if you delete the file, the `AddOn` and the resources it created are not deleted. To delete the resources, use `kubectl delete`.

```console
$ sudo rm /var/lib/rancher/k3s/server/manifests/greeting.yaml
$ kubectl get addons --namespace kube-system -o name | grep greeting
addon.k3s.cattle.io/greeting
$ kubectl get configmap greeting --namespace auto
NAME       DATA   AGE
greeting   1      12s
$ kubectl delete namespace auto
namespace "auto" deleted
```

When you do not want to install a component that k3s installs, stop it with `--disable`. For example, you create a cluster that does not use Traefik with `--disable=traefik`. You can also put an empty file with the `.skip` extension added to the manifest's file name (`traefik.yaml.skip`).

## HelmChart: install Helm charts automatically

k3s includes a Helm Controller, and you can install Helm charts with a resource called `HelmChart`. The options of `helm install` can be written as fields of `HelmChart`. If you put it in the manifest directory, the chart is installed every time you create a cluster.

| Field | `helm` option |
|---|---|
| `spec.chart` | The chart's name |
| `spec.repo` | The URL of the chart repository (`--repo`) |
| `spec.version` | The chart's version (`--version`) |
| `spec.targetNamespace` | The namespace to install into (`--namespace`) |
| `spec.createNamespace` | Create the namespace (`--create-namespace`) |
| `spec.set` | Override values (`--set`) |
| `spec.valuesContent` | Write values in YAML (`--values`) |

Install the `podinfo` chart with a `HelmChart`.

```yaml
apiVersion: helm.cattle.io/v1
kind: HelmChart
metadata:
  name: podinfo
  namespace: kube-system
spec:
  repo: https://stefanprodan.github.io/podinfo
  chart: podinfo
  version: 6.17.0
  targetNamespace: demo
  createNamespace: true
  set:
    replicaCount: "2"
```

```console
$ kubectl apply -f podinfo-chart.yaml
helmchart.helm.cattle.io/podinfo created
$ kubectl get helmchart podinfo --namespace kube-system
NAME      REPO                                     CHART     VERSION   TARGETNAMESPACE   BOOTSTRAP   FAILED
podinfo   https://stefanprodan.github.io/podinfo   podinfo   6.17.0    demo                          False
$ kubectl get jobs --namespace kube-system | grep helm-install-podinfo
helm-install-podinfo           Complete   1/1           3s         3s
$ kubectl get deployments --namespace demo
NAME      READY   UP-TO-DATE   AVAILABLE   AGE
podinfo   2/2     2            2           2s
```

The Helm Controller creates a Job named `helm-install-podinfo`, and the Pod of that Job runs `helm` to install the chart. What got installed is an ordinary release when you look at it with the `helm` command.

```console
$ helm list --namespace demo
NAME   	NAMESPACE	REVISION	UPDATED                                	STATUS  	CHART         	APP VERSION
podinfo	demo     	1       	2026-12-07 01:36:38.331209179 +0000 UTC	deployed	podinfo-6.17.0	6.17.0
```

If you delete the `HelmChart`, the Helm Controller uninstalls the release.

```console
$ kubectl delete helmchart podinfo --namespace kube-system
helmchart.helm.cattle.io "podinfo" deleted from kube-system namespace
$ helm list --namespace demo
NAME	NAMESPACE	REVISION	UPDATED	STATUS	CHART	APP VERSION
```

## HelmChartConfig: change the settings of a bundled component

When you want to change the values of a chart that k3s installs, such as Traefik, write the values in a `HelmChartConfig` without rewriting the manifest file. If you create one with the same name and namespace as the target `HelmChart`, its `valuesContent` is layered over the default values.

```yaml
apiVersion: helm.cattle.io/v1
kind: HelmChartConfig
metadata:
  name: traefik
  namespace: kube-system
spec:
  valuesContent: |-
    logs:
      general:
        level: DEBUG
```

If you put this in `/var/lib/rancher/k3s/server/manifests`, the Traefik chart is installed again with these values. This example shows the syntax and was not run. The order of priority for values is: the chart's defaults, then `valuesContent` of the `HelmChart`, then `valuesContent` of the `HelmChartConfig`, then `spec.set` of the `HelmChart`, with each later one taking priority.

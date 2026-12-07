# Environment variables and configuration files

## `kubectl`

| Name | Content |
|---|---|
| `KUBECONFIG` | The kubeconfig files to read. When there are several, separate them with a colon on Linux and macOS and a semicolon on Windows. The default is `~/.kube/config` ([`kubectl config`: kubeconfig and contexts](../manifest/kubeconfig.md)) |
| `KUBERC` | The `kuberc` file (preferences for how `kubectl` behaves). The default is `~/.kube/kuberc` |
| `KUBE_EDITOR`, `EDITOR` | The editor that `kubectl edit` and similar commands open. `KUBE_EDITOR` takes priority |
| `KUBECTL_EXTERNAL_DIFF` | An external command that `kubectl diff` uses to show differences |
| `KUBECACHEDIR` | The directory that holds the cache of API information |

| File | Content |
|---|---|
| `~/.kube/config` | The kubeconfig |
| `~/.kube/kuberc` | The `kuberc` file |
| `~/.kube/cache` | The cache of API information |

## Helm

`helm env` lists the current values ([Installing Helm](../helm/install.md)).

| Name | Content |
|---|---|
| `HELM_CACHE_HOME` | The directory that holds the cache |
| `HELM_CONFIG_HOME` | The directory that holds configuration (such as the list of repositories) |
| `HELM_DATA_HOME` | The directory that holds data (such as plugins) |
| `HELM_NAMESPACE` | The default namespace |
| `HELM_KUBECONTEXT` | The kubeconfig context to use |
| `HELM_DRIVER` | How release records are stored: `secret` (the default), `configmap`, `memory`, or `sql` |
| `HELM_MAX_HISTORY` | The number of release history entries to keep |
| `HELM_DEBUG` | Enables debug output |
| `HELM_REGISTRY_CONFIG` | The file with OCI registry credentials |
| `HELM_REPOSITORY_CONFIG` | The file with the list of repositories |
| `HELM_REPOSITORY_CACHE` | The directory that holds the cache of repository indexes |

## k3s

`k3s server --help` shows the environment variable that corresponds to each option. The main ones are listed here. In the configuration file, you use the option's name as the key, not the environment variable ([`config.yaml`: put startup options in a configuration file](../k3s/config.md)).

| Name | Corresponding option | Content |
|---|---|---|
| `K3S_TOKEN` | `--token` | The shared secret for joining the cluster |
| `K3S_URL` | `--server` | The URL of the server that an agent connects to |
| `K3S_NODE_NAME` | `--node-name` | The node's name |
| `K3S_KUBECONFIG_MODE` | `--write-kubeconfig-mode` | The permissions of the kubeconfig file |
| `K3S_DATA_DIR` | `--data-dir` | The directory that holds data |
| `K3S_CONFIG_FILE` | `--config` | The location of the configuration file |
| `K3S_CLUSTER_INIT` | `--cluster-init` | Creates a new cluster with embedded etcd |
| `K3S_DATASTORE_ENDPOINT` | `--datastore-endpoint` | The connection target of an external datastore |

The install script accepts `INSTALL_K3S_VERSION` (the version), `INSTALL_K3S_CHANNEL` (the release channel), and `INSTALL_K3S_EXEC` (the arguments to pass to k3s).

| File | Content |
|---|---|
| `/etc/rancher/k3s/config.yaml` | The configuration file |
| `/etc/rancher/k3s/config.yaml.d/*.yaml` | Additional configuration files |
| `/etc/rancher/k3s/k3s.yaml` | The administrator's kubeconfig |
| `/var/lib/rancher/k3s/server/manifests` | Manifests that are applied automatically |
| `/var/lib/rancher/k3s/server/node-token` | The token that agents use when they join |

## Argo CD

| Name | Content |
|---|---|
| `ARGOCD_SERVER` | The server that the `argocd` command connects to (without `https://`). It takes the place of `--server` |
| `ARGOCD_AUTH_TOKEN` | The token used for authentication |
| `ARGOCD_OPTS` | Options added to every `argocd` command (such as `--grpc-web`) |
| `ARGOCD_CONFIG_DIR` | The directory where the `argocd` command keeps its configuration (login information). The default is `~/.config/argocd` |

Argo CD's main settings are in the ConfigMap `argocd-cm` in the `argocd` namespace (for example, `timeout.reconciliation`, the interval for checking Git repositories).

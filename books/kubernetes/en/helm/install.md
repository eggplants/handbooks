# Installing Helm

Helm, like `kubectl`, is a client that runs on your own PC. The cluster needs no special component. Helm reads where to connect from the same kubeconfig as `kubectl`. Before you install it, check which cluster versions it can be combined with ([Requirements](../intro/requirements.md)).

## Homebrew

```console
$ brew install helm
```

## `mise`

```console
$ mise use --global helm@4.3.2
```

## Official binaries

On Linux, you fetch a tarball that contains the executable from `get.helm.sh`. The version and the CPU are in the file name. After downloading, verify the file with the checksum at the same location.

```console
$ curl -fsSLO https://get.helm.sh/helm-v4.3.2-linux-amd64.tar.gz
$ curl -fsSL https://get.helm.sh/helm-v4.3.2-linux-amd64.tar.gz.sha256sum | sha256sum --check
helm-v4.3.2-linux-amd64.tar.gz: OK
$ tar -xzf helm-v4.3.2-linux-amd64.tar.gz
$ install -D -m 0755 linux-amd64/helm ~/.local/bin/helm
$ ~/.local/bin/helm version
version.BuildInfo{Version:"v4.3.2", GitCommit:"8346aaa55e7161f7c547212d0a87f01367976727", GitTreeState:"clean", GoVersion:"go1.27.4", KubeClientVersion:"v1.37"}
```

After you confirm that `sha256sum --check` printed `OK`, put the executable in a directory on your `PATH`.

You can also install the latest Helm 4 with the official install script, which detects the CPU and the version and installs in the same steps.

```console
$ curl -fsSL -o get_helm.sh https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-4
$ chmod 700 get_helm.sh
$ ./get_helm.sh
```

## Other package managers

| Method | Command |
|---|---|
| apt | Register the Helm repository, then `sudo apt-get install helm` |
| Scoop | `scoop install helm` |
| winget | `winget install Helm.Helm` |
| Chocolatey | `choco install kubernetes-helm` |

## Checking the installation

```console
$ helm version
version.BuildInfo{Version:"v4.3.2", GitCommit:"8346aaa55e7161f7c547212d0a87f01367976727", GitTreeState:"clean", GoVersion:"go1.27.4", KubeClientVersion:"v1.37"}
```

`KubeClientVersion` is the version of the Kubernetes client that this Helm builds in. Helm 4.3 can be combined with clusters from Kubernetes 1.34 to 1.37.

You can check the directories that Helm uses and its connection settings with `helm env`.

```console
$ helm env | grep -E 'HELM_(CACHE|CONFIG|DATA)_HOME|KUBECONTEXT|NAMESPACE'
HELM_CACHE_HOME="/home/alice/.cache/helm"
HELM_CONFIG_HOME="/home/alice/.config/helm"
HELM_DATA_HOME="/home/alice/.local/share/helm"
HELM_KUBECONTEXT=""
HELM_NAMESPACE="default"
```

The list of chart repositories is kept in the configuration directory, and downloaded charts are kept in the cache directory. You choose the cluster to connect to with `KUBECONFIG` and `--kube-context`. The namespace is `-n` (`--namespace`).

## Shell completion

`helm completion` prints a completion script.

```bash
# Put this in ~/.bashrc
source <(helm completion bash)
```

```zsh
# Put this in ~/.zshrc
source <(helm completion zsh)
```

# Installing `kubectl`

`kubectl` is a command-line tool that sends requests to the Kubernetes API server. Almost every operation on a cluster, such as creating a Pod, inspecting its state, and reading logs, goes through this command. It is developed in the same repository as Kubernetes itself and has the same version number. Before you install it, check which cluster versions it can be combined with ([Requirements](requirements.md)).

## Homebrew

Homebrew on macOS and Linux has a formula that you can install under the name `kubectl`.

```console
$ brew install kubectl
```

The formula's real name is `kubernetes-cli`, and `kubectl` is an alias for it. Homebrew installs the latest version.

## `mise`

`mise` has `kubectl` in its registry. You can install a pinned version.

```console
$ mise use --global kubectl@1.37.2
```

## Official binaries

On Linux, the basic method is to download the executable directly and put it in place. You write the version and the CPU architecture (such as amd64 or arm64) in the URL. Verify the downloaded executable with the SHA-256 checksum that is distributed at the same location.

```console
$ curl -fsSLO https://dl.k8s.io/release/v1.37.2/bin/linux/amd64/kubectl
$ curl -fsSLO https://dl.k8s.io/release/v1.37.2/bin/linux/amd64/kubectl.sha256
$ echo "$(cat kubectl.sha256)  kubectl" | sha256sum --check
kubectl: OK
```

When `kubectl: OK` appears, put the executable in a directory on your `PATH`. Here it goes in `~/.local/bin`. With `-D`, `install` creates the destination directory if it does not exist. To use `kubectl` system-wide, put it in `/usr/local/bin`, for example with `sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl`.

```console
$ install -D -m 0755 kubectl ~/.local/bin/kubectl
$ ~/.local/bin/kubectl version --client
Client Version: v1.37.2
Kustomize Version: v5.8.1
```

## Other package managers

You can also install it by the following methods.

| Method | Command |
|---|---|
| apt | Register the Kubernetes repository, then `sudo apt-get install -y kubectl` |
| dnf | Register the Kubernetes repository, then `sudo dnf install -y kubectl` |
| zypper | Register the Kubernetes repository, then `sudo zypper install -y kubectl` |
| snap | `sudo snap install kubectl --classic` |
| Scoop | `scoop install kubectl` |
| winget | `winget install -e --id Kubernetes.kubectl` |
| Chocolatey | `choco install kubernetes-cli` |

The apt, dnf, and zypper repositories (<https://pkgs.k8s.io>) have a separate URL for each minor version. For example, the URL for the 1.37 series is `https://pkgs.k8s.io/core:/stable:/v1.37/deb/` (for apt). When you move up to another minor version, rewrite the repository URL.

## Checking the installation

`kubectl version --client` shows only the client version.

```console
$ kubectl version --client
Client Version: v1.37.2
Kustomize Version: v5.8.1
```

`Kustomize Version` is the version of Kustomize that `kubectl` has built in. You use it in [Kustomize: bases and overlays](../kustomize/README.md).

Without `--client`, the command also shows the version of the API server it connects to. If there is no kubeconfig that says where to connect, `kubectl` tries to connect to an API server at `localhost:8080`. If nothing is running there, an error saying that it could not connect appears after the client version. Here, the state is reproduced by pointing `KUBECONFIG` at a file that does not exist.

```console
$ KUBECONFIG=$HOME/none kubectl version
Client Version: v1.37.2
Kustomize Version: v5.8.1
The connection to the server localhost:8080 was refused - did you specify the right host or port?
```

[Setting up a cluster with k3s](k3s.md) explains how to create a kubeconfig with k3s.

## Shell completion

`kubectl completion` prints a script that completes subcommands and resource names. Add the following line to your shell's configuration file, and completion works in new shells. With bash, install the bash-completion package first.

```bash
# Put this in ~/.bashrc
source <(kubectl completion bash)
```

```zsh
# Put this in ~/.zshrc
source <(kubectl completion zsh)
```

If zsh reports `compdef: command not found`, run `autoload -Uz compinit` and `compinit` at the top of `~/.zshrc`.

If you add a short alias such as `k`, make completion work for the alias too. zsh completes aliases automatically. In bash, add `complete`.

```bash
# Put this in ~/.bashrc
alias k=kubectl
complete -o default -F __start_kubectl k
```

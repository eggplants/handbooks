# Installing Argo CD

Argo CD consists of a server that you install in the cluster and the `argocd` command that you operate from your machine. You install it in the cluster with Kubernetes manifests.

## Installing into the cluster

Apply the manifest file that the project distributes to a dedicated namespace, `argocd`. To pin the version, use the Git tag (`v3.6.3`) in the URL.

```console
$ kubectl create namespace argocd
namespace/argocd created
$ kubectl apply -n argocd --server-side --force-conflicts -f https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.3/manifests/install.yaml | tail -n 5
networkpolicy.networking.k8s.io/argocd-dex-server-network-policy serverside-applied
networkpolicy.networking.k8s.io/argocd-notifications-controller-network-policy serverside-applied
networkpolicy.networking.k8s.io/argocd-redis-network-policy serverside-applied
networkpolicy.networking.k8s.io/argocd-repo-server-network-policy serverside-applied
networkpolicy.networking.k8s.io/argocd-server-network-policy serverside-applied
```

`--server-side` is required. Among Argo CD's CRDs, the ApplicationSet one is larger than the annotation limit (262144 bytes) that `kubectl apply` writes, so it cannot be applied without server-side apply ([`kubectl apply` / `kubectl diff`: apply the declared state](../manifest/apply.md)). `--force-conflicts` tells it to overwrite and carry on when it conflicts with fields that another manager owns, and it is part of the official procedure.

`install.yaml` is for a standard installation, in which Argo CD installs applications into the cluster where it runs. There are others, such as `namespace-install.yaml`, which needs fewer privileges, and `ha/install.yaml`, a high-availability configuration.

Check what was installed.

```console
$ kubectl get pods --namespace argocd
NAME                                                READY   STATUS    RESTARTS   AGE
argocd-application-controller-0                     1/1     Running   0          46s
argocd-applicationset-controller-56846db5fb-kjck4   1/1     Running   0          46s
argocd-dex-server-5fd759dd9-pkcxs                   1/1     Running   0          46s
argocd-notifications-controller-84cb67fc5d-kg7ds    1/1     Running   0          46s
argocd-redis-86d4d669f7-gj5pc                       1/1     Running   0          46s
argocd-repo-server-966c64566-vpm49                  1/1     Running   0          46s
argocd-server-677c666df4-tzg4d                      1/1     Running   0          46s
```

| Pod | Role |
|---|---|
| `argocd-server` | The API server and the Web UI. The `argocd` command connects here too |
| `argocd-repo-server` | Fetches Git repositories and generates manifests (it also renders Helm and Kustomize) |
| `argocd-application-controller` | Compares each Application's state with the cluster and syncs it |
| `argocd-applicationset-controller` | Creates Applications from ApplicationSets |
| `argocd-redis` | A cache |
| `argocd-dex-server` | An authentication broker for logging in with external accounts |
| `argocd-notifications-controller` | Sends notifications about changes in an Application's state |

You can check the resource kinds that Argo CD added with `kubectl api-resources`.

```console
$ kubectl api-resources --api-group=argoproj.io
NAME              SHORTNAMES         APIVERSION             NAMESPACED   KIND
applications      app,apps           argoproj.io/v1alpha1   true         Application
applicationsets   appset,appsets     argoproj.io/v1alpha1   true         ApplicationSet
appprojects       appproj,appprojs   argoproj.io/v1alpha1   true         AppProject
```

## Installing the `argocd` command

The `argocd` command connects to the Argo CD server and operates on Applications. Homebrew has an `argocd` formula, and you can also install a pinned version with `mise`.

```console
$ brew install argocd
$ mise use --global argocd@3.6.3
```

On Linux, you fetch the executable from the GitHub release. The checksums are in the release's `cli_checksums.txt`.

```console
$ curl -fsSL -o argocd https://github.com/argoproj/argo-cd/releases/download/v3.6.3/argocd-linux-amd64
$ curl -fsSL https://github.com/argoproj/argo-cd/releases/download/v3.6.3/cli_checksums.txt | grep 'argocd-linux-amd64$' | awk '{print $1 "  argocd"}' | sha256sum --check
argocd: OK
$ install -D -m 0755 argocd ~/.local/bin/argocd
$ ~/.local/bin/argocd version --client --short
argocd: v3.6.3+b4accc4
```

## Logging in

`argocd-server` is not exposed outside the cluster. To connect from your machine, forward a local port with `kubectl port-forward`. `kubectl port-forward` occupies the terminal while it runs. Do the following operations in a different terminal.

```console
$ kubectl port-forward svc/argocd-server -n argocd 8085:443
Forwarding from 127.0.0.1:8085 -> 8080
Forwarding from [::1]:8085 -> 8080
```

When Argo CD is installed, it creates an initial password for the `admin` user and stores it in the Secret `argocd-initial-admin-secret` in the `argocd` namespace. You can read it with `argocd admin initial-password`. Log in with this password. The server's certificate is self-signed, so add `--insecure` to skip verification.

```console
$ argocd login localhost:8085 --username admin --password "$(argocd admin initial-password -n argocd | head -n 1)" --insecure
'admin:login' logged in successfully
Context 'localhost:8085' updated
$ argocd version --short
argocd: v3.6.3+b4accc4
argocd-server: v3.6.3
```

The login information is saved in `~/.config/argocd/config` and used by later `argocd` commands. Use the initial password only for the first login. After you change it with `argocd account update-password`, delete `argocd-initial-admin-secret` with `kubectl delete`.

Open the Web UI at the forwarded <https://localhost:8085>. Log in as the same `admin` user, and you can see the state of Applications as diagrams.

# `kubectl config`: kubeconfig and contexts

Where does `kubectl` learn which cluster to connect to, and as whom? The answer is a file called a kubeconfig. When there are several places to connect to, such as a development k3s, a cluster for verification, and a production cluster, this configuration is the unit you switch between.

## The structure of a kubeconfig

A kubeconfig is a YAML file, and by default it is at `~/.kube/config`. It holds three lists and the name of the one that is in use now.

![A context combines a cluster, a user, and a namespace](../images/kubeconfig.svg)

| Key | Content |
|---|---|
| `clusters` | The URL of the API server to connect to, and information about the CA that verifies the server certificate |
| `users` | Authentication information, such as a client certificate and key, a token, or a command that performs authentication |
| `contexts` | A name given to a combination of a cluster and a user (and a default namespace) |
| `current-context` | The name of the context in use now |

The kubeconfig that k3s creates holds just one set, in which the cluster, user, and context are all named `default`. `kubectl config get-contexts` lists the contexts. The one marked with `*` is the context in use now.

```console
$ kubectl config get-contexts
CURRENT   NAME      CLUSTER   AUTHINFO   NAMESPACE
*         default   default   default
```

## Adding connection targets

Create a connection to another cluster as a new kubeconfig file. If you give `kubectl config` a file with `--kubeconfig`, it writes to that file. Here, you create a configuration that connects to a staging cluster at `staging.example.com` with the token of a user named `alice`. `example.com` is a name reserved for examples, so this cluster does not exist.

```console
$ kubectl config --kubeconfig=$HOME/.kube/config-staging set-cluster staging --server=https://staging.example.com:6443
Cluster "staging" set.
$ kubectl config --kubeconfig=$HOME/.kube/config-staging set-credentials alice --token=alice-token
User "alice" set.
$ kubectl config --kubeconfig=$HOME/.kube/config-staging set-context staging --cluster=staging --user=alice --namespace=web
Context "staging" created.
```

`set-cluster` and `set-credentials` register the cluster and the user, and `set-context` combines the two and a default namespace into a context named `staging`.

## Combining several files

The kubeconfig that `kubectl` reads is determined in the following order.

1. The file specified with `--kubeconfig`
2. The files listed in the environment variable `KUBECONFIG`. When there are several, separate them with a colon on Linux and macOS and a semicolon on Windows. If there are several, they are merged and read as one configuration
3. `~/.kube/config`

List two files in `KUBECONFIG` and look at the contexts.

```console
$ KUBECONFIG=$HOME/.kube/config:$HOME/.kube/config-staging kubectl config get-contexts
CURRENT   NAME      CLUSTER   AUTHINFO   NAMESPACE
*         default   default   default
          staging   staging   alice      web
```

Both `default` and `staging` are visible. Specifying `KUBECONFIG` every time is a nuisance, so write `export KUBECONFIG=...` in your shell's configuration file. When you want to combine the files into one, `kubectl config view --flatten` prints the merged contents.

## Switching contexts

You change the context in use with `kubectl config use-context`.

```console
$ export KUBECONFIG=$HOME/.kube/config:$HOME/.kube/config-staging
$ kubectl config use-context staging
Switched to context "staging".
$ kubectl config current-context
staging
```

`use-context` writes `current-context` to the kubeconfig file. When you are merging several files, it rewrites the first of the files listed in `KUBECONFIG`.

To use a different context for just one run of `kubectl`, add `--context`. The file is not rewritten. If the request cannot reach the target, it fails on the client side. Here, `staging.example.com` does not exist, so the lookup of the name fails (`no such host`).

```console
$ kubectl config use-context default
Switched to context "default".
$ kubectl --context staging --request-timeout=5s get nodes 2>&1 | tail -n 1
Unable to connect to the server: dial tcp: lookup staging.example.com on 127.0.0.53:53: no such host
```

`--request-timeout` is the upper limit on the time to wait for a response. When the name cannot be resolved, the command fails without waiting. A few log lines that begin with `E` and carry the same message come out first, so only the last line is shown.

You change the namespace in a context with `kubectl config set-context`. `--current` refers to the current context.

```console
$ kubectl config set-context --current --namespace=kube-system
Context "default" modified.
$ kubectl get pods
NAME                                      READY   STATUS      RESTARTS        AGE
coredns-577d995dff-88n5h                  1/1     Running     0               4m7s
helm-install-gateway-api-crd-79wmj        0/1     Completed   0               4m7s
helm-install-traefik-crd-tlhlp            0/1     Completed   0               4m7s
helm-install-traefik-xrql7                0/1     Completed   1 (3m57s ago)   4m7s
local-path-provisioner-56c6584955-t8ck5   1/1     Running     0               4m7s
metrics-server-778c4649b4-6zdkj           1/1     Running     0               4m7s
svclb-traefik-0468dc76-4vt8n              2/2     Running     0               3m55s
traefik-68df944ff7-lkx5q                  1/1     Running     0               3m55s
$ kubectl config set-context --current --namespace=default
Context "default" modified.
```

`kubectl config view --minify` prints only the parts related to the context in use. Of the authentication information, the token is hidden as `REDACTED`.

```console
$ kubectl config view --minify --context staging
apiVersion: v1
clusters:
- cluster:
    server: https://staging.example.com:6443
  name: staging
contexts:
- context:
    cluster: staging
    namespace: web
    user: alice
  name: staging
current-context: staging
kind: Config
users:
- name: alice
  user:
    token: REDACTED
```

## `kuberc`: set your `kubectl` preferences

Whereas a kubeconfig decides where to connect, `kuberc` is a file that decides how `kubectl` itself behaves. You write it in `~/.kube/kuberc`, and you can define aliases for `kubectl` commands and default values for options. It does not contain a connection target or passwords. `kuberc` has been a beta feature since Kubernetes 1.34.

An alias is registered as a `kubectl` subcommand with arguments and options attached in advance. The following configuration creates an alias so that `kubectl gp` runs `kubectl get pods -o wide`, and it adds `--interactive`, an option that asks for confirmation, to `kubectl delete` by default.

```yaml
apiVersion: kubectl.config.k8s.io/v1beta1
kind: Preference
aliases:
  - name: gp
    command: get
    prependArgs:
      - pods
    options:
      - name: output
        default: wide
defaults:
  - command: delete
    options:
      - name: interactive
        default: "true"
```

```console
$ cp kuberc-sample.yaml ~/.kube/kuberc
$ kubectl run web --image=nginx:1.29
pod/web created
$ kubectl gp
NAME   READY   STATUS    RESTARTS   AGE   IP           NODE    NOMINATED NODE   READINESS GATES
web    1/1     Running   0          1s    10.42.0.58   node1   <none>           <none>
$ echo n | kubectl delete pod web
You are about to delete the following 1 resource(s):
pod/web
Do you want to continue? (y/N): deletion is cancelled
```

`kubectl gp` produced the same output as `kubectl get pods -o wide`. `kubectl delete` asked for confirmation before deleting, because `--interactive` is now enabled by default. You can read the current settings with `kubectl kuberc view` and change them from the command line with `kubectl kuberc set`. An alias cannot have the same name as a built-in command. After you have tried it, delete `~/.kube/kuberc`.

```console
$ kubectl kuberc view | head -n 8
aliases:
- command: get
  name: gp
  options:
  - default: wide
    name: output
  prependArgs:
  - pods
```

# Setting up a cluster with k3s

Without a cluster at hand, Kubernetes is something you can only read about. Every example in this book runs on a k3s cluster.

k3s is a lightweight Kubernetes distribution. It packs the Kubernetes control plane components into one executable so that a single machine can run them. Development takes place at <https://github.com/k3s-io/k3s>. It is written in Go and licensed under the Apache License 2.0. Its README says that it is a distribution that satisfies Kubernetes conformance.

Besides k3s, tools for creating a cluster on your own machine include kind and minikube. This book uses k3s because one script installs it, because it comes with Ingress (the HTTP entry point) and a persistent volume mechanism from the start, and because you can try the examples in this book as they are.

## Installing with the install script

On a Linux machine, run the install script. The script uses `sudo` unless you are root.

```console
$ curl -sfL https://get.k3s.io | sh -
```

To pin a version, pass the k3s version in the environment variable `INSTALL_K3S_VERSION`.

```console
$ curl -sfL https://get.k3s.io | INSTALL_K3S_VERSION=v1.37.2+k3s1 sh -
```

The script registers k3s as a systemd (or openrc) service and starts it. If the machine reboots or the process dies, the service starts again automatically. The script also puts `kubectl`, `crictl`, `ctr`, `k3s-killall.sh`, and `k3s-uninstall.sh` in `/usr/local/bin` and writes the kubeconfig to `/etc/rancher/k3s/k3s.yaml`.

Registering the service needs root and systemd, so this book did not run this procedure. The output from here on comes from connecting to a cluster that runs the same version of k3s (v1.37.2+k3s1).

## Connecting with `kubectl`

The `kubectl` that k3s installs reads `/etc/rancher/k3s/k3s.yaml` by default. Only root can read `/etc/rancher/k3s/k3s.yaml`, so use the k3s `kubectl` with `sudo`.

```console
$ sudo kubectl get nodes
```

To connect from a `kubectl` or `helm` that you installed yourself, copy the kubeconfig to your home directory and make yourself its owner. `kubectl` reads `~/.kube/config` by default.

```console
$ mkdir -p ~/.kube
$ sudo cp /etc/rancher/k3s/k3s.yaml ~/.kube/config
$ sudo chown "$USER" ~/.kube/config
```

To connect from another machine, change `server` in the copied kubeconfig to the address of the k3s machine (for example, `https://192.168.100.11:6443`).

You can read the contents of a kubeconfig with `kubectl config view`. The contents of certificates and keys are omitted.

```console
$ kubectl config view
apiVersion: v1
clusters:
- cluster:
    certificate-authority-data: DATA+OMITTED
    server: https://127.0.0.1:6443
  name: default
contexts:
- context:
    cluster: default
    user: default
  name: default
current-context: default
kind: Config
users:
- name: default
  user:
    client-certificate-data: DATA+OMITTED
    client-key-data: DATA+OMITTED
```

The `server` it connects to is `https://127.0.0.1:6443`, and the cluster, context, and user are all named `default`. The [`kubectl config`: kubeconfig and contexts](../manifest/kubeconfig.md) section explains what these mean.

## Checking that it is running

Run `kubectl get nodes` and check that the node is `Ready`.

```console
$ kubectl get nodes
NAME    STATUS   ROLES           AGE   VERSION
node1   Ready    control-plane   51s   v1.37.2+k3s1
$ kubectl version
Client Version: v1.37.2
Kustomize Version: v5.8.1
Server Version: v1.37.2+k3s1
```

The `+k3s1` on the Server Version is a suffix that k3s adds to the Kubernetes version. The Client Version and Server Version match down to the minor version, so they are within the supported range of combinations.

## What comes preinstalled

In addition to the basic components of a cluster, k3s installs add-ons such as DNS, Ingress, and persistent volumes from the start.

| Feature | What k3s installs | Where this book uses it |
|---|---|---|
| Container runtime | containerd | — |
| Pod network | flannel | The ports in [Requirements](requirements.md) |
| DNS inside the cluster | CoreDNS | [DNS names for Services](../network/dns.md) |
| Ingress | Traefik | [Ingress: expose an application over HTTP](../network/ingress.md) |
| LoadBalancer Services | ServiceLB | [NodePort and LoadBalancer](../network/exposure.md) |
| NetworkPolicy | kube-router | [NetworkPolicy: restrict traffic between Pods](../network/policy.md) |
| Persistent volumes | local-path-provisioner | [PersistentVolumeClaim: use storage that persists](../storage/pvc.md) |
| Resource usage | metrics-server | [`kubectl autoscale`: add Pods as the load grows](../scheduling/autoscale.md) |

You can check the default mechanisms for Ingress and persistent volumes like this.

```console
$ kubectl get ingressclass
NAME                CONTROLLER                      PARAMETERS   AGE
traefik (default)   traefik.io/ingress-controller   <none>       33s
$ kubectl get storageclass
NAME                   PROVISIONER             RECLAIMPOLICY   VOLUMEBINDINGMODE      ALLOWVOLUMEEXPANSION   AGE
local-path (default)   rancher.io/local-path   Delete          WaitForFirstConsumer   false                  50s
```

The entries marked `(default)` are the ones used when you do not specify one.

## Cleaning up

You can remove a k3s installed with the install script by using a script that the installation created. Run `k3s-uninstall.sh` on a server node and `k3s-agent-uninstall.sh` on an agent node.

```console
$ /usr/local/bin/k3s-uninstall.sh
```

Uninstalling stops every Pod that k3s runs. It also deletes the cluster database and the data in the persistent volumes that local-path-provisioner created. If you have data you want to keep, take it out first.

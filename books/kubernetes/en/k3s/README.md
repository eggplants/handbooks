# How k3s is organized

k3s packs Kubernetes into one executable named `k3s`. The API server, scheduler, controllers, kubelet, and kube-proxy are all inside a single process, and containerd is bundled too. Run one command on one machine, and a cluster is running.

```console
$ k3s --version
k3s version v1.37.2+k3s1 (f6973cb8)
go version go1.26.10
$ k3s --help | sed -n '/^COMMANDS/,/^GLOBAL/p'
COMMANDS:
   server           Run management server
   agent            Run node agent
   kubectl          Run kubectl
   crictl           Run crictl
   ctr              Run ctr
   token            Manage tokens
   etcd-snapshot    Manage etcd snapshots
   secrets-encrypt  Control secrets encryption and keys rotation
   certificate      Manage K3s certificates
   completion       Install shell completion script
   help, h          Shows a list of commands or help for one command

GLOBAL OPTIONS:
```

`k3s server` does the work of both the control plane and a node, and `k3s agent` does only the work of a node. `k3s kubectl`, `k3s crictl`, and `k3s ctr` call the bundled `kubectl`, `crictl` (which inspects the container runtime), and `ctr` (which operates containerd directly).

![The k3s server does the work of the control plane, the datastore, and a node. An agent does only the work of a node and connects to the server](../images/k3s-architecture.svg)

The differences between a server and an agent are as follows.

| | `k3s server` | `k3s agent` |
|---|---|---|
| Control plane | Runs it | Does not run it |
| Datastore | Has one | Does not have one |
| kubelet, container runtime, Pod network | Runs them | Runs them |
| What it connects to | Listens as the cluster's API server | Connects to the server specified with `--server` |

A server also runs as a node by default, so one machine makes a complete cluster. A node that you add as an agent connects to port 6443 on the server and joins the cluster.

## The datastore

By default, the datastore that stores the cluster's state is SQLite. k3s embeds kine in its process, which translates SQLite into the etcd API. When you need redundancy, you can use embedded etcd (`--cluster-init`). There are also configurations that use an external MySQL, PostgreSQL, or etcd. The SQLite data is at `/var/lib/rancher/k3s/server/db` on the server node.

```console
$ sudo ls /var/lib/rancher/k3s/server/db
state.db
state.db-shm
state.db-wal
```

## Where things are

k3s keeps its state and configuration in fixed places.

| Location | Content |
|---|---|
| `/etc/rancher/k3s/k3s.yaml` | The administrator's kubeconfig |
| `/etc/rancher/k3s/config.yaml` | k3s's configuration file ([`config.yaml`: put startup options in a configuration file](config.md)) |
| `/var/lib/rancher/k3s/server/manifests` | Manifests that are applied automatically ([Automatic manifest deployment and HelmChart](manifests.md)) |
| `/var/lib/rancher/k3s/server/db` | The SQLite datastore |
| `/var/lib/rancher/k3s/server/token` | The token that servers use for joining and encryption |
| `/var/lib/rancher/k3s/storage` | The data of local-path volumes |

```console
$ sudo ls /var/lib/rancher/k3s/server
agent-token
cred
db
etc
kine.sock
manifests
node-token
static
tls
token
```

The control plane components are not Pods but part of the `k3s` process, so they are not visible from `kubectl`. You read the logs as the systemd service's logs with `journalctl -u k3s` (`k3s-agent` on an agent node).

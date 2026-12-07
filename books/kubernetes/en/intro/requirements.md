# Requirements

When you first try Kubernetes, the first question is which machine runs what. The tools you install on your own PC and the conditions that the machines running the cluster must meet are separate matters, so think about them separately.

## Tools that run on your machine

`kubectl`, Helm's `helm`, and Argo CD's `argocd` are clients that connect to servers over HTTPS, and they run on Linux, macOS, and Windows. `kubectl` and `helm` connect to the Kubernetes API server according to a kubeconfig, a file that records where to connect. `argocd` connects to the Argo CD API server (`argocd-server`) that you pass to `argocd login`. The [`kubectl config`: kubeconfig and contexts](../manifest/kubeconfig.md) section explains kubeconfig.

The `kubectl` binary is distributed for Linux (amd64, 386, arm, arm64, s390x, ppc64le), macOS (amd64, arm64), and Windows (amd64, 386, arm64).

Each of these tools works only with a certain range of cluster versions.

| Tool | Cluster versions it works with |
|---|---|
| `kubectl` | Within one minor version of the API server, older or newer. If the API server is 1.37, then 1.36, 1.37, and 1.38 |
| Helm 4.3 | Kubernetes 1.34 through 1.37 |
| Argo CD 3.6 | Tested with Kubernetes 1.34 through 1.37 |

Kubernetes maintains release branches for the three most recent minor versions. A version whose support has ended no longer receives fixes.

## Machines that run k3s

k3s runs on Linux. The supported CPU architectures are x86_64, armhf, and arm64. To run a cluster on macOS or Windows, run it inside a Linux virtual machine.

The minimum hardware requirements are 2 cores and 2 GB of memory for a server node, and 1 core and 512 MB of memory for an agent node. A server is a node that runs the control plane, and an agent is a node that runs only containers. The server in this book (`node1`) also runs Pods.

Open the following ports for communication between nodes.

| Port | Direction | Purpose |
|---|---|---|
| TCP 6443 | Agent to server | The Kubernetes API server |
| UDP 8472 | Between nodes | The Pod network (flannel VXLAN) |
| TCP 10250 | Between nodes | The kubelet API. The API server and metrics-server connect to it (the traffic of `kubectl logs` and `kubectl top` goes through it) |
| TCP 2379 and 2380 | Between servers | Only when you make the cluster redundant with embedded etcd |

The k3s documentation recommends disabling firewalls such as ufw on Ubuntu and Debian and firewalld on RHEL-family systems. If you leave one enabled, you must also allow Pod traffic (by default 10.42.0.0/16) and Service traffic (by default 10.43.0.0/16), in addition to the ports above.

By default, a node's name is its hostname, and names cannot be duplicated within a cluster. If you use several machines with the same hostname, set the node name with `K3S_NODE_NAME` or start k3s with `--with-node-id`.

## The environment for the examples in this book

The examples in this book ran on a one-node cluster, `node1` (a server, IP address 192.168.100.11). In chapters that need more than one node, the examples ran with `node2` (an agent, 192.168.100.12) added, and the start of the chapter says so.

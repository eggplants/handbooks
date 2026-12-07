# Adding nodes, backups, and upgrades

A cluster is not finished once you create it. When capacity runs short, you add nodes. For when something breaks, you take backups of the state. When a new version comes out, you update.

The examples in this section ran on a two-node cluster: `node1` (server) with `node2` (agent) added.

## Adding a node

To add an agent, start k3s on the new machine with the server's URL and the token. The token is at `/var/lib/rancher/k3s/server/node-token` on the server.

```console
$ sudo cat /var/lib/rancher/k3s/server/node-token
K10449184439374ac6e965ab4af52e62f06985a01a74622f66c20275656caaa01cc::server:handbook-token
```

If you pass the install script's environment variables `K3S_URL` and `K3S_TOKEN`, k3s is installed as an agent.

```console
$ curl -sfL https://get.k3s.io | K3S_URL=https://192.168.100.11:6443 K3S_TOKEN=<token> sh -
```

When `K3S_URL` is set, the script installs k3s as an agent. A node's hostname must not be duplicated within the cluster. If it is duplicated, set the name with `K3S_NODE_NAME`. The node that joined appears in `kubectl get nodes`.

```console
$ kubectl get nodes
NAME    STATUS   ROLES           AGE   VERSION
node1   Ready    control-plane   30m   v1.37.2+k3s1
node2   Ready    <none>          29s   v1.37.2+k3s1
```

A `ROLES` of `<none>` means an agent node. A server node shows `control-plane`.

To remove a node, move its Pods off first and then delete the node from the cluster.

```console
$ kubectl drain node2 --ignore-daemonsets --delete-emptydir-data
node/node2 cordoned
Warning: ignoring DaemonSet-managed Pods: kube-system/svclb-traefik-0468dc76-c88p7
node/node2 drained
$ kubectl delete node node2
node "node2" deleted
$ kubectl get nodes
NAME    STATUS   ROLES           AGE   VERSION
node1   Ready    control-plane   30m   v1.37.2+k3s1
```

`kubectl delete node` also deletes the Secret that records the node's password (`NODE-NAME.node-password.k3s`). The node password is a per-node authentication value that the agent creates at startup. If you forget `kubectl delete node` when you remove a node, then when you reinstall a node with the same name, the passwords do not match and joining is refused. To uninstall k3s's agent from the machine you removed, run `/usr/local/bin/k3s-agent-uninstall.sh`.

## Backing up SQLite

The default datastore, SQLite, can be backed up just by copying the directory, with no special command (if you stop k3s before copying, the state of the files is consistent). Save the server's token too. The token is used to encrypt the confidential data in the datastore. When you restore from the backup, the backup is unusable without the same token.

```console
$ sudo cp -a /var/lib/rancher/k3s/server/db /tmp/db-backup
$ sudo cp /var/lib/rancher/k3s/server/token /tmp/db-backup/token
$ sudo ls -l /tmp/db-backup
total 33864
-rw-r--r-- 1 root root 21135360 Dec  7 01:37 state.db
-rw-r--r-- 1 root root    32768 Dec  7 01:37 state.db-shm
-rw-r--r-- 1 root root 13501272 Dec  7 01:37 state.db-wal
-rw------- 1 root root       91 Dec  7 01:37 token
```

To restore, stop k3s, put the backup contents back into `/var/lib/rancher/k3s/server/db`, set the token to the same value, and start k3s.

## Backing up embedded etcd

A cluster that uses embedded etcd (one created with `--cluster-init`) has a snapshot feature. By default, snapshots are taken automatically every 12 hours, and up to 5 are kept on each server node. To take one by hand, use `k3s etcd-snapshot save`. Here, you try it on a separate server (`etcd1`) created with `--cluster-init`.

```console
$ k3s etcd-snapshot save --name demo 2>&1 | grep -E 'Saving|saved|Snapshot' | cut -c1-200
time="2026-12-07T01:40:26Z" level=info msg="Snapshot demo-etcd1-1796607627 saved."
$ k3s etcd-snapshot ls
Name                  Location                                                              Size    Created
demo-etcd1-1796607627 file:///var/lib/rancher/k3s/server/db/snapshots/demo-etcd1-1796607627 8294432 2026-12-07T01:40:27Z
```

A snapshot is saved as a file in `${data-dir}/server/db/snapshots` on the node. Copy the file outside the cluster. There is also a setting that replicates snapshots to S3-compatible object storage automatically.

To restore from a snapshot, stop k3s and run `k3s server` with `--cluster-reset` and the path to the snapshot.

```console
$ k3s-killall.sh
$ k3s server --cluster-reset --cluster-reset-restore-path=<snapshot-path>
```

When `Managed etcd cluster membership has been reset, restart without --cluster-reset flag now.` is displayed, start k3s again without `--cluster-reset`. Restoring rewinds the cluster's state, so stop the clients that connect from outside first.

## Upgrading

Upgrading k3s means replacing the binary with the new version and restarting. If you run the install script again with `INSTALL_K3S_VERSION` specified, it replaces the binary and restarts.

```console
$ curl -sfL https://get.k3s.io | INSTALL_K3S_VERSION=v1.37.3+k3s1 sh -
```

The environment variables and arguments that you passed to the install script must be passed again when you re-run it, or the earlier values are lost. If you write the settings in the configuration file, as in [`config.yaml`: put startup options in a configuration file](config.md), they do not depend on how you run the script.

The order of upgrades is the servers first, one at a time, and then the agents. To follow Kubernetes's version skew policy (the range of version differences allowed between components), raise the minor version one step at a time. Going from 1.35 to 1.37 goes through 1.36.

If you specify a release channel, you can update to the channel's latest version without choosing a version. Set the channel's name in `INSTALL_K3S_CHANNEL`. `stable` (the default) is the stable release and `latest` is the newest release, and there are also channels for each minor version, such as `v1.37`.

If updating many nodes by hand is a burden, you can use system-upgrade-controller, which Rancher made. It updates nodes one after another from inside the cluster, following the steps you write in a resource called a `Plan`.

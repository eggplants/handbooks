# `config.yaml`: put startup options in a configuration file

You change how k3s behaves with startup options. If you pass environment variables or arguments to the install script, the earlier values are lost when you run the script again. If you write the list of options in a file, you can reproduce the same settings regardless of how you installed k3s.

## Writing the configuration file

When k3s starts, it reads `/etc/rancher/k3s/config.yaml`. A key in the file is an option's name with the leading `--` removed. For options that you can give several times (such as `--node-label`), write a YAML list. For boolean options, write `true` or `false`.

```yaml
# /etc/rancher/k3s/config.yaml
node-label:
  - role=demo
write-kubeconfig-mode: "0644"
```

It means the same as the following command line.

```console
$ k3s server --node-label role=demo --write-kubeconfig-mode 0644
```

If you put the file in place and restart k3s, the settings take effect.

```console
$ sudo tee /etc/rancher/k3s/config.yaml < k3s-config.yaml
# /etc/rancher/k3s/config.yaml
node-label:
  - role=demo
write-kubeconfig-mode: "0644"
$ sudo systemctl restart k3s
$ kubectl get nodes -L role
NAME    STATUS   ROLES           AGE   VERSION        ROLE
node1   Ready    control-plane   46m   v1.37.2+k3s1   demo
```

`node1` now has the label `role=demo`. The settings are read again at every restart.

## Splitting the configuration file

If you put `.yaml` files under `/etc/rancher/k3s/config.yaml.d/`, they are loaded in name order and layered after `config.yaml`. When the same key appears, the value in the later file takes priority. If you add `+` to the end of a key, the value is appended to the earlier list instead of replacing it.

```yaml
# /etc/rancher/k3s/config.yaml.d/10-extra.yaml
node-label+:
  - zone=a
```

This file keeps the `role=demo` label and adds `zone=a`. Without the `+`, `role=demo` would be replaced by `zone=a`. You can split differences for each environment, or settings you add later, into separate files. This example shows the syntax and was not run.

## Combining with the command line

Besides the configuration file, you can also specify settings with command-line arguments and with environment variables (names that start with `K3S_`; `k3s server --help` shows the environment variable for each option). When you use the configuration file and command-line arguments together, both are loaded, and for the same key the command-line argument takes priority. For options that you can repeat (such as `--node-label`), the command-line values are added to the configuration file's values even without a `+`.

In a setup with several servers, some settings, such as `--cluster-cidr` and `--disable`, must be the same across the servers. If they differ, a server that joins later cannot join and fails with a configuration mismatch error.

## Cleaning up

Undo the setting that you added in the example.

```console
$ sudo rm /etc/rancher/k3s/config.yaml
$ kubectl label node node1 role-
node/node1 unlabeled
```

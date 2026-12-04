# `tailscale ssh`: SSH without keys

Distributing public keys to each server and managing `authorized_keys` gets out of hand as the number of servers grows. Tailscale SSH treats membership of the tailnet itself as authentication and lets you log in over SSH without distributing keys.

## Enabling it on the accepting side

On the node that accepts SSH connections, enable `--ssh`.

```console
$ tailscale set --ssh
```

If the policy has no SSH rule, connections are refused even after you enable it.

```console
$ tailscale ssh alice@server hostname
tailscale: tailnet policy does not permit you to SSH to this node
Connection closed by UNKNOWN port 65535
```

The message says that the tailnet policy does not allow SSH to this node. How to write the rules is explained in [`ssh` rules: who can log in as which user](../acl/ssh-rules.md). For these examples the policy has a rule that lets the nodes of one user log in to each other as `root` or as any non-root user.

```json
{
  "ssh": [
    {
      "action": "accept",
      "src": ["autogroup:member"],
      "dst": ["autogroup:self"],
      "users": ["autogroup:nonroot", "root"]
    }
  ]
}
```

## Connecting

Connect with `tailscale ssh <user>@<node>`. The node name is resolved by MagicDNS.

```console
$ tailscale ssh alice@server hostname
server
$ tailscale ssh root@server id
uid=0(root) gid=0(root) groups=0(root)
```

You can also use it from the ordinary `ssh` command. `tailscaled` handles connections to port 22 on the node's Tailscale address, so the OS `sshd` does not need to be running.

```console
$ ssh -o StrictHostKeyChecking=accept-new alice@server hostname
server
Warning: Permanently added 'server' (ED25519) to the list of known hosts.
```

You cannot connect as a user the policy does not allow.

```console
$ tailscale ssh bob@server hostname
tailscale: tailnet policy does not permit you to SSH as user "bob"
Connection closed by UNKNOWN port 65535
```

## Host keys

`tailscaled` manages the host key of the Tailscale SSH server, and the key reaches the other nodes through the control server. `tailscale ssh` uses that key to verify the destination.

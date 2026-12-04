# `tailscale status` / `tailscale ip`: list peers and look up IP addresses

When you ask yourself, "What was the IP address of that server?", run `tailscale status`. It lists the nodes that have joined.

```console
$ tailscale status
100.64.0.1  laptop  alice  linux  -                                   
100.64.0.2  server  alice  linux  active; direct 198.51.100.20:41412  
```

From the left, the columns are the IP address, name, owner, OS, and state. A state of `-` means the node is online and has not exchanged traffic yet. A node that has communicated but is now quiet shows `idle`, and an offline node shows `offline` and the time it was last seen. A node that is communicating now starts with `active`, followed by `direct` and the peer's address if the connection is direct, or `relay` and the DERP name if it goes through DERP. The number of bytes exchanged is shown last, as `tx` and `rx`.

## Narrowing the list

`--active` shows only the nodes that are communicating. `--self=false` and `--peers=false` remove the node itself and the other nodes from the list, respectively.

```console
$ tailscale status --active
100.64.0.1  laptop  alice  linux  -                                   
100.64.0.2  server  alice  linux  active; direct 198.51.100.20:41412  
```

## Machine-readable output

When you use it from a script, `--json` prints everything as JSON. The field definitions for each version are in `ipn/ipnstate/ipnstate.go` in the repository. The format may change in the future, and the help text says so as well. For an example of use, see [Read `tailscale status --json` with `jq`](../recipes/jq.md).

## `tailscale ip`: print your own or a peer's IP address

`tailscale ip` prints only IP addresses. Without an argument it prints your own, and if you pass a node name or IP address it prints that node's.

```console
$ tailscale ip
100.64.0.1
fd7a:115c:a1e0::1
$ tailscale ip -4 server
100.64.0.2
```

`-4` prints only IPv4 and `-6` only IPv6. `-1` prints just one of the two. It is for putting the address in a shell variable and passing it to another command.

```console
$ curl -s -m 5 http://$(tailscale ip -4 server):80/ ; echo "exit code: $?"
exit code: 7
```

In this example `curl` fails because `server` does not have port 80 open. Reaching a node and having a port open on that node are two different things.

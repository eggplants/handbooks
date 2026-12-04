# The relationship between `tailscaled` and `tailscale`

When you run `tailscale up`, the command itself is not what joins the tailnet. `tailscale` is only a front end that passes your request to the `tailscaled` that is already running, and `tailscaled` does all the rest: WireGuard encryption, NAT traversal, setting up the virtual interface and routes, and configuring DNS.

![The tailscale command makes requests to tailscaled through a Unix domain socket, and tailscaled connects to the control server and to peer devices](../images/daemon-cli.svg)

The two are connected by a Unix domain socket. On Linux the default location is `/var/run/tailscale/tailscaled.sock`, and `--socket` changes it. The state of `tailscaled` (the login result, keys, and received files) is stored in `/var/lib/tailscale` when it runs as a systemd service. The following output is from `laptop`, the node used in this book's examples.

```console
$ ls -l /var/run/tailscale/tailscaled.sock
srw-rw-rw- 1 root root 0 Dec  4 13:32 /var/run/tailscale/tailscaled.sock
$ ls /var/lib/tailscale
derpmap.cached.json
dns-cache
files
profile-data
tailscaled.log.conf
tailscaled.state
```

`tailscaled.state` holds the login result, so you do not have to log in again after restarting `tailscaled`. If `tailscaled` is stopped, `tailscale` can do nothing; it reports that there is nothing to connect to and exits.

## Disconnecting

To leave the tailnet temporarily, use `tailscale down`. The login result is kept, so you can return with `tailscale up`.

```console
$ tailscale down
$ tailscale status
Tailscale is stopped.
$ tailscale up
$ tailscale status
100.64.0.1  laptop  alice  linux  -                    
100.64.0.2  server  alice  linux  idle, tx 796 rx 860  
```

`tailscale down` only stops the connection; it does not remove the node on the control server's side. To give up a node, use `tailscale logout` ([Login methods](login.md)).

## Operating as a non-root user

By default the socket is owned by root. A user who wants to run `tailscale` without `sudo` can be registered with `tailscale set --operator=<username>`.

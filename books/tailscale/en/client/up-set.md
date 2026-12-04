# `tailscale up` / `tailscale set`: change settings

A node has many settings: `--hostname` sets the node's name, `--accept-routes` accepts the routes that other nodes advertise, and so on. Three commands deal with them, `tailscale up`, `tailscale set`, and `tailscale get`, and they work on different principles (`get` only reads values).

## `tailscale up`: restate everything

When you pass setting flags to `tailscale up`, **you must specify not only the setting you want to change but every setting that is already set to a non-default value.** If even one is missing, the command changes nothing and shows the command line with the missing settings added.

```console
$ tailscale up --hostname=laptop2
Error: changing settings via 'tailscale up' requires mentioning all
non-default flags. To proceed, either re-run your command with --reset or
use the command below to explicitly mention the current value of
all non-default settings:

	tailscale up --hostname=laptop2 --login-server=http://hs:8080
```

Running the command again in the form it shows works. But you end up writing values you have already set, such as `--login-server`, every time. With `--reset`, any setting you do not specify returns to its default.

## `tailscale set`: change only what you specify

`tailscale set` changes only the flags you specify. Unlike `up`, it has no defaults of its own and does not touch the other settings.

```console
$ tailscale set --hostname=laptop2
$ tailscale status
100.64.0.1  laptop2  alice  linux  -                                   
100.64.0.2  server   alice  linux  active; direct 198.51.100.20:37694  
```

The node's name is reflected on the control server too. The `Hostname` column of `headscale nodes list` changes to `laptop2`.

## `tailscale get`: view current values

`tailscale get <setting>` prints one value, and `tailscale get all` prints all of them.

```console
$ tailscale get hostname
laptop2
$ tailscale get all
NAME                           VALUE
accept-dns                     true
accept-routes                  false
advertise-connector            false
advertise-exit-node            false
advertise-routes               
auto-update                    false
exit-node                      
exit-node-allow-lan-access     false
hostname                       laptop2
netfilter-mode                 on
nickname                       
operator                       
relay-server-port              
relay-server-static-endpoints  
report-posture                 false
shields-up                     false
snat-subnet-routes             true
ssh                            false
stateful-filtering             false
update-check                   true
webclient                      false
```

## Main settings

| Setting | Description |
|---|---|
| `--hostname` | The node's name. The default is the OS hostname |
| `--accept-dns` | Use the DNS settings that the control server distributes (enabled by default). [MagicDNS: address nodes by name](dns.md) |
| `--accept-routes` | Use the routes that other nodes advertise. [Subnet routers: connect a LAN](subnet.md) |
| `--advertise-routes` | Advertise the routes of the LAN that this node connects to |
| `--advertise-exit-node` | Offer this node as an exit node. [Exit nodes: send all traffic through one node](exit-node.md) |
| `--exit-node` | The node that relays all your traffic |
| `--ssh` | Run a Tailscale SSH server. [`tailscale ssh`: SSH without keys](ssh.md) |
| `--shields-up` | Refuse all connections from other nodes |
| `--operator` | The Unix user who can operate without `sudo` |

The flags that only `up` accepts (`--login-server`, `--auth-key`, `--force-reauth`, and others) are settings that relate to logging in. The full list is in [`tailscale` command reference](../appendix/cli.md).

# `tailscale` command reference

This is the list of subcommands that `tailscale --help` prints. Each links to the chapter of this book that covers it. The version is 1.104.7.

## Connection and settings

| Command | Description | Chapter in this book |
|---|---|---|
| `tailscale up` | Connect to the tailnet. Log in if necessary | [`tailscale up`: join a tailnet](../basics/up.md) |
| `tailscale down` | Disconnect. The login result is kept | [The relationship between `tailscaled` and `tailscale`](../client/README.md) |
| `tailscale set` | Change only the settings you specify | [`tailscale up` / `tailscale set`: change settings](../client/up-set.md) |
| `tailscale get` | Print the current value of a setting | Same as above |
| `tailscale login` | Only log in | [Login methods](../client/login.md) |
| `tailscale logout` | Expire the node's key and leave the tailnet | Same as above |
| `tailscale switch` | Switch to another logged-in account | Same as above |
| `tailscale configure` | Change the host's configuration to suit a feature | Not covered |
| `tailscale syspolicy` | Diagnose MDM and system policy settings | Not covered |

## Status and diagnostics

| Command | Description | Chapter in this book |
|---|---|---|
| `tailscale status` | Print the state of `tailscaled` and the nodes | [`tailscale status` / `tailscale ip`: list peers and look up IP addresses](../basics/status.md) |
| `tailscale ip` | Print Tailscale IP addresses | Same as above |
| `tailscale ping` | Ping a node at the Tailscale layer and check the path | [`tailscale ping`: check the connection path](../basics/ping.md) |
| `tailscale netcheck` | Analyze the state of the local network | Same as above |
| `tailscale whois` | Print the node and owner for an IP address | [`tailscale nc` / `tailscale whois`: connect to a peer and identify it](../client/nc-whois.md) |
| `tailscale whoami` | Print the name and owner of this node | Same as above |
| `tailscale dns` | Diagnose the state of DNS forwarding | [MagicDNS: address nodes by name](../client/dns.md) |
| `tailscale metrics` | Print metrics | [Troubleshooting](../client/diagnose.md) |
| `tailscale bugreport` | Print an identifier for bug reports | Same as above |
| `tailscale version` | Print the version | [Installing Tailscale](../intro/install.md) |
| `tailscale licenses` | Print open-source license information | Not covered |

## Communication and sharing

| Command | Description | Chapter in this book |
|---|---|---|
| `tailscale nc` | Connect standard input and output to a port on a node | [`tailscale nc` / `tailscale whois`: connect to a peer and identify it](../client/nc-whois.md) |
| `tailscale ssh` | Log in to a Tailscale node over SSH | [`tailscale ssh`: SSH without keys](../client/ssh.md) |
| `tailscale file` | Send and receive files | [`tailscale file`: send files](../client/file.md) |
| `tailscale serve` | Expose a local service to the tailnet | [`tailscale serve`: expose a port to the tailnet](../client/serve.md) |
| `tailscale funnel` | Expose a local service to the internet | [Features that do not work with `headscale`](../client/saas-only.md) |
| `tailscale service` | Operate Tailscale Services | Not covered |
| `tailscale exit-node` | List the nodes that can be exit nodes | [Exit nodes: send all traffic through one node](../client/exit-node.md) |
| `tailscale drive` | Share a directory over the tailnet | [Features that do not work with `headscale`](../client/saas-only.md) |
| `tailscale cert` | Obtain a TLS certificate | Same as above |
| `tailscale lock` | Operate tailnet lock | Same as above |
| `tailscale appc-routes` | Print the routes held by the App Connector | Not covered |

## Others

| Command | Description |
|---|---|
| `tailscale web` | Run a web server for operating `tailscale`. It is meant for devices such as a NAS that you want to operate through a screen |
| `tailscale systray` | Run a system tray application |
| `tailscale update` | Update to the latest version or to a specified version |
| `tailscale wait` | Wait until the Tailscale interface and IP address are available |
| `tailscale completion` | Print a shell completion script |

## Common flags

`--socket` specifies the path of the `tailscaled` socket. The default is `/var/run/tailscale/tailscaled.sock`.

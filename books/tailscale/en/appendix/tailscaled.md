# `tailscaled` flags and environment variables

This page collects the flags shown by `tailscaled --help` that you use day to day. When you install from a package, write them in `FLAGS` in `/etc/default/tailscaled` and the systemd service reads them. The version is 1.104.7.

## Main flags

| Flag | Description |
|---|---|
| `--socket` | The path of the Unix socket for the service. The default is `/var/run/tailscale/tailscaled.sock` |
| `--state` | The absolute path of the state file. With `mem:`, the state is not saved and the node is ephemeral |
| `--statedir` | The directory for state, TLS certificates, received files, and so on |
| `--port` | The UDP port used for WireGuard and direct connections. `0` means choose automatically. The package's default `PORT` is `41641` |
| `--tun` | The name of the virtual interface. With `userspace-networking`, TUN is not used ([`--tun=userspace-networking`: run without root](../client/userspace.md)) |
| `--socks5-server` | The listen address of the SOCKS5 server (example: `localhost:1055`) |
| `--outbound-http-proxy-listen` | The listen address of the HTTP proxy |
| `--no-logs-no-support` | Stop sending logs. Support is no longer available either |
| `--config` | The path of the configuration file |
| `--debug` | The listen address of the debug server |
| `--verbose` | How detailed the logs are. A larger value is more detailed |
| `--cleanup` | Clean up the system state and exit |
| `--version` | Print the version and exit |

## Environment variables

These are the environment variables that `tailscaled` reads and that this book mentions.

| Variable | Description |
|---|---|
| `TS_NO_LOGS_NO_SUPPORT` | If `true`, stops sending logs, the same as `--no-logs-no-support` |
| `TS_LOG_TARGET` | Changes where logs are sent from the default Tailscale server |
| `TS_DEBUG_FIREWALL_MODE` | Chooses the method used to manipulate the firewall from `iptables`, `nftables`, and `auto` |

The environment variables that the official container image reads (`TS_AUTHKEY`, `TS_HOSTNAME`, `TS_EXTRA_ARGS`, and others) are collected in [Add a container to a tailnet](../recipes/container.md).

## About sending logs

If the control server tells it to, `tailscaled` sends its operational logs to Tailscale Inc.'s servers. The headscale setting `logtail.enabled` is off by default. The description in the configuration file says that enabling it sends the clients' logs to Tailscale Inc. ([`config.yaml`: the configuration file](../headscale/config.md)). To be safe, the examples in this book ran every `tailscaled` with `--no-logs-no-support`.

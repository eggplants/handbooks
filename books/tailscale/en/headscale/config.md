# `config.yaml`: the configuration file

The headscale configuration lives in a single YAML file. When you install from a package, it is at `/etc/headscale/config.yaml`, and `-c` or the environment variable `HEADSCALE_CONFIG` can point to another location. A template for the file is `config-example.yaml` in the repository; use the one from the same tag as the version you run.

**A configuration change takes effect only after you restart headscale.** The exception is the policy file, which is reread when you send SIGHUP ([The policy controls the tailnet](../acl/README.md)).

## The configuration in this book's environment

The following is part of the configuration used in this book's examples, with comments and blank lines removed.

```console
$ grep -v -e '^\s*#' -e '^\s*$' /etc/headscale/config.yaml | head -42
---
server_url: http://hs:8080
listen_addr: 0.0.0.0:8080
metrics_listen_addr: 0.0.0.0:9090
grpc_listen_addr: 127.0.0.1:50443
grpc_allow_insecure: false
trusted_proxies: []
noise:
  private_key_path: /var/lib/headscale/noise_private.key
prefixes:
  v4: 100.64.0.0/10
  v6: fd7a:115c:a1e0::/48
  allocation: sequential
derp:
  server:
    enabled: false
    region_id: 999
    region_code: "headscale"
    region_name: "Headscale Embedded DERP"
    verify_clients: true
    stun_listen_addr: "0.0.0.0:3478"
    private_key_path: /var/lib/headscale/derp_server_private.key
    automatically_add_embedded_derp_region: true
    ipv4: 198.51.100.1
    ipv6: 2001:db8::1
  urls:
    - https://controlplane.tailscale.com/derpmap/default
  paths: []
  auto_update_enabled: true
  update_frequency: 3h
disable_check_updates: true
node:
  expiry: 0
  ephemeral:
    inactivity_timeout: 30m
  routes:
    ha:
      probe_interval: 10s
      probe_timeout: 5s
database:
  type: sqlite
  debug: false
```

So that other containers can reach it, this book's environment sets `listen_addr` and `metrics_listen_addr` to `0.0.0.0`. `server_url` is the headscale address that is announced to clients, and `listen_addr` is the address headscale actually listens on. If you put headscale behind a reverse proxy, the two take different values.

After editing the configuration, check it with `headscale configtest`.

```console
$ headscale configtest
2026-12-04T13:34:43Z INF Opening database database=sqlite3 path=/var/lib/headscale/db.sqlite
```

**When `server_url` uses HTTP on a port other than 443, nodes that had already joined may not come back after headscale restarts.** In this book's environment (`http://hs:8080`), the nodes were still offline more than a minute after a restart. The node's log showed `controlhttp: forcing port 443 dial due to recent noise dial`, and it was trying to connect to HTTPS on port 443. This is probably why the headscale documentation recommends HTTPS on port 443 for production. The examples in this book were arranged so that no restart was needed.

## Main settings

| Key | Description |
|---|---|
| `server_url` | The address that clients connect to. With a port other than 443, clients can get confused in some situations |
| `listen_addr` | The address and port to listen on |
| `metrics_listen_addr` | The listener for metrics and debugging. Do not expose it externally. `null` disables it |
| `grpc_listen_addr` | The gRPC listener |
| `noise.private_key_path` | The private key used for communication with clients |
| `prefixes.v4` / `prefixes.v6` | The IP address ranges assigned to nodes. The defaults are `100.64.0.0/10` and `fd7a:115c:a1e0::/48` |
| `prefixes.allocation` | How addresses are allocated: `sequential` (from the address after the last one assigned) or `random` |
| `derp.server.enabled` | Enables the built-in DERP server. Disabled by default ([DERP: relay servers](derp.md)) |
| `derp.urls` | The URLs of the DERP maps to fetch. The default is the one Tailscale publishes |
| `node.expiry` | How long a node's authentication is valid. `0` means no expiry |
| `node.ephemeral.inactivity_timeout` | How long after its connection drops an ephemeral node is deleted |
| `database.type` | `sqlite` or `postgres` |
| `tls_cert_path` / `tls_key_path` | Serve TLS with a certificate you provide yourself |
| `tls_letsencrypt_hostname` | Obtain a certificate automatically from Let's Encrypt |
| `log.level` | From `panic` to `trace`. The default is `info` |
| `policy.mode` | Where the policy is stored: `file` or `database` |
| `policy.path` | The policy file |
| `dns.*` | MagicDNS and name resolution ([DNS settings](dns.md)) |
| `unix_socket` | The socket that the `headscale` command connects to |
| `logtail.enabled` | Have clients send their logs to Tailscale Inc. Disabled by default |
| `taildrop.enabled` | Enables Taildrop. Enabled by default |

## Where the `headscale` command connects

Administrative commands such as `headscale users list` connect, through `unix_socket`, to the socket that `headscale serve` creates. The permissions of this socket are set by `unix_socket_permission` (the default is `0770`). The user who runs administrative commands must belong to its group.

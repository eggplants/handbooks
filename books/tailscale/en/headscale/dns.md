# DNS settings

How MagicDNS names are formed and which servers resolve names are decided in the `dns` section of the headscale configuration. What happens on the node's side is explained in [MagicDNS: address nodes by name](../client/dns.md).

## The `dns` section

This book's environment is configured as follows.

```console
$ sed -n '/^dns:/,/^unix_socket:/p' /etc/headscale/config.yaml | grep -v -e '^\s*#' -e '^\s*$'
dns:
  magic_dns: true
  base_domain: example.com
  override_local_dns: true
  nameservers:
    global:
      - 1.1.1.1
      - 1.0.0.1
      - 2606:4700:4700::1111
      - 2606:4700:4700::1001
    split: {}
  search_domains: []
  extra_records_path: /var/lib/headscale/extra-records.json
unix_socket: /var/run/headscale/headscale.sock
```

| Key | Description |
|---|---|
| `magic_dns` | Enable MagicDNS. Node names become resolvable |
| `base_domain` | The domain attached to node names. The name becomes `<node name>.<base_domain>` |
| `override_local_dns` | Replace the node's DNS with the settings distributed. If `false`, the node's original DNS stays |
| `nameservers.global` | The servers to ask when resolving names outside the tailnet |
| `nameservers.split` | Use different servers for different domains (split DNS) |
| `search_domains` | The search domains distributed to nodes |
| `extra_records` | Custom A and AAAA records to add to MagicDNS |
| `extra_records_path` | The same content, held in a JSON file. headscale detects changes to the file |

**Never make `base_domain` a real domain.** If you specify `example.com`, every `example.com` name is resolved inside the tailnet, so the real `example.com` site becomes invisible from those nodes ([MagicDNS: address nodes by name](../client/dns.md)). Also choose a name that does not overlap with the domain of `server_url`.

## Adding custom records

Besides node names, MagicDNS can resolve names of your own. For example, use this when you run several services on `server` and want to reach each of them by a name such as `grafana.example.com`. Only A and AAAA records are supported.

Write the names and values in a JSON file.

```json
[
  {
    "name": "grafana.example.com",
    "type": "A",
    "value": "100.64.0.2"
  }
]
```

In `dns.extra_records_path` in the configuration, write the absolute path of this file. headscale detects changes to the file, so you do not need to restart it when you rewrite the file. This book's environment had this setting enabled from the start, and the file contained an empty array (`[]`).

**`dns.extra_records` and `dns.extra_records_path` cannot be specified at the same time.** The template contains an empty `extra_records: []`, so delete that line when you specify a path. If you start headscale with it left in, headscale exits with a configuration error saying the two cannot be specified together.

Write the record above in the file and look up the name.

```console
$ tailscale dns query grafana.example.com
DNS query for "grafana.example.com" (A) using internal resolver:

Multiple resolvers available:
  - https://cloudflare-dns.com/dns-query
  - 1.1.1.1
  - 1.0.0.1
  - 2606:4700:4700::1111
  - 2606:4700:4700::1001

Response code: RCodeSuccess

Name                  TTL  Class      Type   Body
----                  ---  -----      ----   ----
grafana.example.com.  5    ClassINET  TypeA  100.64.0.2
$ ping -c 1 grafana.example.com
PING grafana.example.com (100.64.0.2) 56(84) bytes of data.
64 bytes from grafana.example.com (100.64.0.2): icmp_seq=1 ttl=64 time=1.76 ms

--- grafana.example.com ping statistics ---
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 1.756/1.756/1.756/0.000 ms
```

## split DNS

To have only your company's domain queried against the company DNS, write the domain and the server to ask in `nameservers.split`.

```yaml
dns:
  nameservers:
    split:
      corp.example.net:
        - 192.168.1.53
```

The configured route appears under `Split DNS Routes` in `tailscale dns status`.

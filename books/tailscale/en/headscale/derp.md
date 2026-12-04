# DERP: relay servers

For nodes that cannot establish a direct path, a DERP server relays the traffic ([`tailscale ping`: check the connection path](../basics/ping.md)). By default, headscale points clients to the DERP servers that Tailscale Inc. makes available free of charge. You need your own DERP when you do not want to depend on external servers or when you want to reduce latency in a particular region.

## Default behavior

`derp.urls` in the configuration holds the URLs of the DERP maps to fetch, and the default is `https://controlplane.tailscale.com/derpmap/default`. headscale refetches it every `derp.update_frequency` (3 hours by default). The regions listed under `DERP latency` in `tailscale netcheck` come from this map.

## Enabling the built-in DERP server

headscale has a DERP server built in. It is disabled by default; set `derp.server.enabled` to `true` and write the public IP addresses of the headscale server.

```yaml
derp:
  server:
    enabled: true
    ipv4: 198.51.100.1
    ipv6: 2001:db8::1
```

The built-in DERP uses HTTPS (tcp/443) and STUN (udp/3478), so you need to open those ports ([Installing `headscale`](install.md)). According to the documentation, the built-in DERP is added to the list of DERP servers that Tailscale publishes.

## Not using Tailscale's DERP

To use only your own DERP, make `derp.urls` empty.

```yaml
derp:
  server:
    enabled: true
    ipv4: 198.51.100.1
    ipv6: 2001:db8::1
  urls: []
```

**If you empty `derp.urls`, the headscale server becomes the only DERP server, and it becomes a single point of failure.** Before you remove the others, confirm that nodes can connect to the built-in DERP. `tailscale debug derp <region code>` tests a node's connection to a DERP server.

## Adjusting the DERP map

You can adjust the DERP map with YAML files (`derp.paths`): remove a particular region, or add your own server as a region. `derp-example.yaml` in the repository is an example of the syntax.

```yaml
regions:
  1: null
```

This removes the DERP with region ID `1` from the list that is distributed.

The settings in this section assume a headscale exposed over HTTPS, so they were not run in this book's environment (the `hs` container over HTTP). The content is based on the headscale documentation.

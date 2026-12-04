# Features that do not work with `headscale`

Some Tailscale commands work only when the control server provides a special feature. headscale is a compatible implementation, but it does not have everything. In the environment used for the examples in this book, the following commands did not work. This page shows that they fail and what they print.

## `tailscale funnel`: exposure to the internet

While `tailscale serve` exposes a service only inside the tailnet, `tailscale funnel` exposes it to the internet. It needs HTTPS certificates and support on the control server's side, so it does not work with headscale.

```console
$ tailscale funnel 8080
Funnel not available; HTTPS must be enabled. See https://tailscale.com/s/https.
```

## `tailscale cert`: TLS certificates

`tailscale cert` obtains a TLS certificate for a node's name. Issuing certificates is a function of the control server, and headscale does not support it.

```console
$ tailscale cert server.example.com
500 Internal Server Error: your Tailscale account does not support getting TLS certs
```

When you need a certificate, get one by another means, such as your own certificate authority or an ACME client.

## `tailscale lock`: tailnet lock

tailnet lock is a feature that requires the signature of an existing node before a new node can join. headscale does not have this feature. `tailscale lock status` answers that it is not enabled.

```console
$ tailscale lock status
Tailnet Lock is NOT enabled.

This node's tailnet-lock key: tlpub:90c8cd661a40bd76fbce5fe3a0f182dbe0bdc7a8452f4be3cad1fcb5a92a6e10
```

## `tailscale drive`: Taildrive

Taildrive is a feature that shares directories over the tailnet. If you put `drive:share` and `drive:access` in `nodeAttrs` in the policy, the sharing setup goes through, but in this book's environment, access from another node was refused with `taildrive not permitted`. How to write the grants that would allow the access was not tested.

## Features that differ only in display

For some features, the difference from the SaaS lies in the display, not the behavior. Users are shown by user name rather than by email address, and the MagicDNS suffix is the value of `dns.base_domain` instead of `ts.net`. `tailscale update` works independently of the control server, because `tailscaled` asks the distribution source for new versions.

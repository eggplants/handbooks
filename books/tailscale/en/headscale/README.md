# What `headscale` is

The Tailscale SaaS is convenient, but you hand the management information of your tailnet, such as the list of devices, keys, and the policy, to another company's servers. If you would rather manage it on your own server, headscale is software that implements the control server behind a compatible API.

![Devices ask headscale for keys and settings, and communicate with each other directly](../images/headscale-roles.svg)

A single headscale process takes on the roles that Tailscale clients expect of a control server: registering and authenticating nodes, assigning IP addresses to nodes, exchanging WireGuard public keys, distributing the policy, and delivering the MagicDNS configuration. Traffic goes directly between devices and does not pass through headscale.

## Implemented features

The Features section of the headscale documentation says that it supports the following.

- Node registration (web authentication and auth keys) and login through OIDC
- MagicDNS, split DNS, and custom DNS records
- Tags, subnet routers, exit nodes, `autoApprovers`, and route redundancy
- Policy with grants and ACLs, and Tailscale SSH
- A built-in DERP server, Taildrop, and Taildrive

On the other hand, Funnel, HTTPS for `tailscale serve`, and network flow logs are not implemented.

## Users own nodes

headscale groups nodes by the user who owns them. A user is referred to in the policy with a form such as `alice@`.

## How this book uses it

This part uses headscale 0.29.8 to explain installation, configuration, managing users and nodes, DNS and DERP, OIDC, and operations. The examples were run in this book's environment (the `hs` container on a Docker network), and every `headscale` command is run inside `hs`.

```console
$ headscale version
headscale version v0.29.8
commit: 5aeae67c551d681f79e14be45eddac093c604de8
build time: 2026-11-26T15:59:10Z
built with: go1.27.4 linux/amd64
```

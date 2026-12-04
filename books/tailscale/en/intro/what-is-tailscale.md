# What Tailscale is

Tailscale is a mesh VPN that uses WireGuard to connect devices to each other directly. Every device runs `tailscaled` and exchanges encrypted traffic only with the other devices that have joined the same tailnet. The source code of the client is published at [github.com/tailscale/tailscale](https://github.com/tailscale/tailscale); it is written in Go and licensed under BSD-3-Clause. In this book, Tailscale means the `tailscale` command you operate with and the `tailscaled` daemon that keeps running, taken together.

## Two roles

A traditional VPN usually routes all traffic through a VPN server at one site. Tailscale splits the work into two roles and does not send the traffic itself through a server.

One is the control server. It authenticates devices when they join, manages each device's WireGuard public key and IP address, and distributes the policy that says who may communicate with whom. Device traffic does not pass through it. The other is the traffic between devices, which `tailscaled` sends directly to the peer over WireGuard.

![The control server only hands out keys and settings; devices talk to each other directly](../images/control-and-data.svg)

Only when two devices cannot connect directly does a relay server called DERP (Designated Encrypted Relay for Packets) relay the traffic. The traffic stays encrypted with WireGuard while it is carried, so even the operator of the DERP server cannot read it. `tailscale status` and `tailscale ping` show which path is in use ([`tailscale ping`: check the connection path](../basics/ping.md)).

## Two choices for the control server

The control server is implemented separately from the `tailscaled` client. The default is the service (SaaS) that Tailscale Inc. operates: create an account, log in with a browser, and you can use it. Its server-side source code, however, is not public.

The other choice is [headscale](https://github.com/juanfont/headscale). headscale is open-source software that reimplements the Tailscale control server with a compatible API; it is licensed under BSD-3-Clause and written in Go. You run it on your own server and give its address to the clients with `--login-server`.

All the examples in this book were run against headscale. It differs from the SaaS in three ways: users appear by user name rather than by email address, the MagicDNS suffix is the `base_domain` you configure instead of `ts.net`, and you can log in with an auth key or the `headscale` command instead of a browser. Features that exist only in the SaaS (Funnel, `tailscale cert`, tailnet lock) do not work with headscale, so they are collected in [Features that do not work with `headscale`](../client/saas-only.md).

## Terms used in this book

| Term | Meaning |
|---|---|
| tailnet | The set of devices that have joined the same control server. A private network in which only those devices can communicate with each other |
| node | A device that has joined a tailnet. A laptop, a server, and a container each count as one node |
| peer | Another node in the tailnet, seen from a given device |
| MagicDNS | The DNS inside the tailnet that resolves node names to IP addresses |
| policy | Rules that say which node may connect to which port of which node |
| DERP | A server that relays traffic between two devices that cannot connect directly |

The terms follow the official documentation of the SaaS.

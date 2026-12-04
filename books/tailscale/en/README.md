# Introduction

You want to get into your home server from a laptop while you are out. The server sits behind your router, so nothing outside can reach it. Opening a port on the router would let you in, but connections from all over the world can then reach that port too. A VPN server is another option, but you would have to take on distributing keys, assigning addresses, and keeping the configuration in sync.

![Comparison of exposing a port on the router and joining a tailnet](images/before-after.svg)

Tailscale is a mesh VPN that takes this work on for you. You install `tailscaled` on the server and on the laptop and join both to the same tailnet. Each gets its own IP address and name, and the two connect directly over encrypted traffic, whatever network they are on. You do not need to open any port on the router.

Tailscale's default control server is a SaaS operated by Tailscale Inc., and its source code is not public. This book explains Tailscale by connecting it to headscale, a compatible implementation that you can run on your own server. The client works the same way with the SaaS.

## Audience

This book is for readers who use the Linux command line every day and have logged in to a server over SSH. You do not need to know WireGuard or VPNs. The headscale chapters are for readers who can set up a server of their own.

## Version

The explanations and examples in this book are based on Tailscale 1.104.7, released on November 12, 2026, and headscale 0.29.8, released on November 26, 2026. Check the versions you have with `tailscale version` and `headscale version`.

## Conventions

Command lines start with `$` to set them apart from their output. The examples were run as root in Docker containers. The nodes are `laptop`, `server`, and `phone`, and `server` is connected to `nas`, which sits on another network (`192.168.1.0/24`). The user is `alice` and the home directory is `/home/alice`. headscale runs in a container named `hs` at `http://hs:8080`. The text says which command was run on which node.

```console
$ tailscale status
100.64.0.1  laptop  alice  linux  -
100.64.0.2  server  alice  linux  -
```

The output in the examples is shown as it was, with these exceptions. Public IP addresses are replaced with `203.0.113.7`, and the bodies of keys with a run of `x`. A warning specific to the container environment (the one about UDP GRO) is left out.

With the SaaS, three things differ from the examples. Users are shown by email address rather than by user name. The MagicDNS domain is `<tailnet name>.ts.net` rather than `example.com`. You log in through the browser with an external account.

## Reading this book

For everyday work, the [Basic usage](basics/README.md) chapter in Part 1 is all you need. Part 2 explains the features by purpose: sending files, exposing ports, connecting a LAN, and SSH. Part 3 covers the policy that decides who can reach what, and Part 4 covers installing and running headscale, your own control server. The recipes in Part 5 combine features into worked examples, and the appendix lists the commands and flags. You can go straight to the part you need.

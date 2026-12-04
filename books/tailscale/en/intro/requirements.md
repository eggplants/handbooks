# Requirements

Whether Tailscale runs on your device depends on its OS and on its outbound network access.

## Operating systems the client runs on

`tailscaled` runs on Linux, Windows, and macOS. On FreeBSD and OpenBSD, how much is supported depends on the feature. The iOS and Android apps use the same code. The GUI apps for macOS, iOS, and Windows put a small interface on top of `tailscaled`, and that interface is closed source. This covers only what the repository's README states.

The examples in this book were run in Linux (Debian 13) containers. The `tailscale` command is used the same way on every OS, but how `tailscaled` is started (a systemd service, a Windows service, a macOS app) differs by OS.

## Required privileges

`tailscaled` creates a virtual network interface (a TUN device) and changes routes, so on Linux it needs root or `CAP_NET_ADMIN`. For environments without those privileges, there is also `--tun=userspace-networking`, which does not use TUN ([`--tun=userspace-networking`: run without root](../client/userspace.md)). A device that acts as a subnet router or an exit node must also have IP forwarding enabled ([Subnet routers: connect a LAN](../client/subnet.md)).

## Network

A device behind NAT can join as long as outbound traffic (UDP and HTTPS) can get out. You do not need to open any port on the router to accept connections. On a network where direct connections cannot be made, DERP carries the traffic instead, so the connection is kept and only gets slower.

If you use headscale, devices must be able to reach the control server. The headscale documentation recommends a server with a public IP address and HTTPS (port 443). To keep everything inside a Docker network, the examples in this book use HTTP, at `http://hs:8080`.

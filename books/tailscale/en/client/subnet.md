# Subnet routers: connect a LAN

Some devices cannot run `tailscaled`: a NAS, a printer, or a network camera at home. If you make one node on the same LAN as those devices a subnet router, other nodes can reach the devices on the LAN through that node.

![A node in the tailnet reaches a device on the LAN through the subnet router](../images/subnet-router.svg)

In this book's environment, `server` is connected to the `192.168.1.0/24` LAN, and `nas` (`192.168.1.20`) sits on that LAN. `laptop` is outside the LAN, so it cannot reach `nas`.

```console
$ curl -s -m 3 http://192.168.1.20/ ; echo "exit code: $?"
exit code: 28
```

## Advertising routes on the router node

On `server`, pass the LAN range to `--advertise-routes`.

```console
$ tailscale set --advertise-routes=192.168.1.0/24
$ tailscale status
100.64.0.2  server  alice  linux  -  
100.64.0.1  laptop  alice  linux  -  

# Health check:
#     - Subnet routing is enabled, but IP forwarding is disabled. Check that IP forwarding is enabled on your machine.
```

The warning at the end of the output says that this node advertises routes while IP forwarding (the OS feature that passes received traffic on to another network) is disabled. **Unless you enable IP forwarding, traffic does not reach the LAN, even after the routes have been advertised and approved.** On Linux, enable it with `sysctl`.

```console
$ sysctl -w net.ipv4.ip_forward=1 net.ipv6.conf.all.forwarding=1
net.ipv4.ip_forward = 1
net.ipv6.conf.all.forwarding = 1
```

To keep it enabled after a reboot, write the same settings in a file under `/etc/sysctl.d/`.

## Approving the routes on the control server

Advertised routes are not used on their own. The headscale administrator approves whether the advertised routes may be used.

```console
$ headscale nodes list-routes
ID | Hostname | Approved | Available      | Serving (Primary)
2  | server   |          | 192.168.1.0/24 |                  
$ headscale nodes approve-routes --identifier 2 --routes 192.168.1.0/24
Node updated
$ headscale nodes list-routes
ID | Hostname | Approved       | Available      | Serving (Primary)
2  | server   | 192.168.1.0/24 | 192.168.1.0/24 | 192.168.1.0/24   
```

`Available` is the advertised routes, `Approved` is the approved routes, and `Serving (Primary)` is the routes actually in use right now. To approve routes automatically, use `autoApprovers` in the policy ([`autoApprovers`: approve routes automatically](../acl/auto-approvers.md)).

## Accepting the routes on the node that uses them

A node that uses the routes enables `--accept-routes`. On Linux clients it is off by default.

```console
$ tailscale set --accept-routes
$ curl -s -m 3 http://192.168.1.20/
hello from nas
$ ip route get 192.168.1.20
192.168.1.20 dev tailscale0 table 52 src 100.64.0.1 uid 0 
    cache 
$ cat /tmp/access.log
192.168.1.10 - - [04/Dec/2026 13:33:59] "GET / HTTP/1.1" 200 -
```

`laptop` reached `nas`. As `ip route get` shows, traffic to `192.168.1.20` enters the interface called `tailscale0` and is delivered to `server`. In `nas`'s access log, the source is not `laptop` but the LAN-side address of `server` (`192.168.1.10`). This is because `--snat-subnet-routes` is on by default, so you do not have to configure a return route to the tailnet on the device.

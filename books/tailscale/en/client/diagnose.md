# Troubleshooting

When a connection fails, the cause can be anywhere: the state of the node, the path, the policy, or the service on the other end. Narrow it down in order, starting from the outermost layer.

## Reading the warnings in `tailscale status`

If a node has a problem, `tailscale status` prints the cause after the list under `# Health check:`. IP forwarding being disabled is one example ([Subnet routers: connect a LAN](subnet.md)). First, make sure nothing appears here.

## Checking the path

Check whether you can reach the other node with `tailscale ping` ([`tailscale ping`: check the connection path](../basics/ping.md)). If there is no reply, either the policy does not allow the traffic or the other node is down. If there is a reply but the OS `ping` fails, the firewall on the other end is the cause.

When direct communication is impossible, traffic switches to a DERP relay. In the following example, all UDP on `server` is dropped so that a direct path cannot be made.

```console
$ iptables -I INPUT -p udp -j DROP
$ tailscale ping -c 4 server
ping "100.64.0.2" timed out
ping "100.64.0.2" timed out
pong from server (100.64.0.2) via DERP(tok) in 17ms
pong from server (100.64.0.2) via DERP(tok) in 17ms
direct connection not established
$ tailscale status
100.64.0.1  laptop  alice  linux  -                    
100.64.0.2  server  alice  linux  active; relay "tok"  
```

The first few pings get no reply, and then replies come back `via DERP(tok)`. `tailscale status` also shows `relay "tok"` instead of `direct`, which marks a direct path. Communication works through DERP too, but the latency is higher. When you cannot make a direct path, check whether the network lets UDP through and whether both sides can traverse NAT.

## Checking the state of the network

`tailscale netcheck` tells you whether UDP works, whether your outward-facing IP address changes with the destination, and which DERP server is nearest ([`tailscale ping`: check the connection path](../basics/ping.md)).

## Viewing metrics

`tailscale metrics print` prints the metrics that `tailscaled` keeps (the number of advertised routes, the number of warnings, the traffic volume, and so on) in Prometheus format.

```console
$ iptables -F
$ tailscale metrics print | head -8
# TYPE tailscaled_advertised_routes gauge
# HELP tailscaled_advertised_routes Number of advertised network routes (e.g. by a subnet router)
tailscaled_advertised_routes 0
# TYPE tailscaled_approved_routes gauge
# HELP tailscaled_approved_routes Number of approved network routes (e.g. by a subnet router)
tailscaled_approved_routes 0
# TYPE tailscaled_health_messages gauge
# HELP tailscaled_health_messages Number of health messages broken down by type.
```

## Reporting to support

`tailscale bugreport` prints an identifier for reporting a problem. For a `tailscaled` that has stopped sending its logs, the identifier says that support is not available.

```console
$ tailscale bugreport
BUG-NO-LOGS-NO-SUPPORT-this-node-has-had-its-logging-disabled
```

The `logtail.enabled` setting in the headscale configuration is off by default. If you enable it, the clients' logs are sent to Tailscale Inc.

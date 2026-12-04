# Exit nodes: send all traffic through one node

You want to reach the internet through your home or office network instead of using the public Wi-Fi at a coffee shop. If you make a node in the tailnet an exit node, other nodes can hand all their traffic bound for outside the tailnet over to that node.

![A node that uses an exit node sends all internet-bound traffic to it, and the exit node goes out to the internet on its behalf](../images/exit-node.svg)

The mechanism is the same as for a subnet router. The only difference is that the advertised route is `0.0.0.0/0` (and `::/0` for IPv6), that is, "all destinations". You need the same IP forwarding setup and route approval.

## Setting up the exit node

```console
$ tailscale set --advertise-exit-node
$ headscale nodes list-routes
ID | Hostname | Approved | Available | Serving (Primary)
2  | server   |          | 0.0.0.0/0 |                  
   |          |          | ::/0      |                  
$ headscale nodes approve-routes --identifier 2 --routes 0.0.0.0/0,::/0
Node updated
```

If you approve either IPv4 or IPv6, the other is approved automatically.

## Using an exit node

On the node that will use it, first list the exit nodes you can choose.

```console
$ tailscale exit-node list

 IP             HOSTNAME               COUNTRY     CITY      STATUS     
 100.64.0.2     server.example.com     -           -         -          

# To view the complete list of exit nodes for a country, use `tailscale exit-node list --filter=` followed by the country name.
# To use an exit node, use `tailscale set --exit-node=` followed by the IP or hostname.
# To have Tailscale suggest an exit node, use `tailscale exit-node suggest`.
```

Pass a node name or IP address to `tailscale set --exit-node` and the traffic switches. Compare the route to `1.1.1.1` before and after the switch.

```console
$ ip route get 1.1.1.1
1.1.1.1 via 198.51.100.1 dev eth0 src 198.51.100.10 uid 0 
    cache 
$ tailscale set --exit-node=server
$ ip route get 1.1.1.1
1.1.1.1 dev tailscale0 table 52 src 100.64.0.1 uid 0 
    cache 
$ curl -s -o /dev/null -w "%{http_code}\n" http://1.1.1.1/
301
$ tailscale status
100.64.0.1  laptop  alice  linux  -                                                             
100.64.0.2  server  alice  linux  active; exit node; direct 198.51.100.20:60071, tx 868 rx 972  
```

The route that first headed to the Docker gateway (`198.51.100.1`) enters `tailscale0` after the switch. `tailscale status` shows `exit node`. To stop using it, set the value to empty.

```console
$ tailscale set --exit-node=
$ ip route get 1.1.1.1
1.1.1.1 via 198.51.100.1 dev eth0 src 198.51.100.10 uid 0 
    cache 
```

## LANs outside the route are not reachable

**An exit node does not relay traffic to the LAN it is connected to.** It behaves like a "guest Wi-Fi": through the exit node you get the internet and nothing else. Even with the exit node in use, you cannot reach `nas` on the `192.168.1.0/24` LAN that `server` is connected to.

```console
$ tailscale set --exit-node=server
$ curl -s -m 3 http://192.168.1.20/ ; echo "exit code: $?"
exit code: 28
$ tailscale set --exit-node=
```

If you also want to reach the LAN, advertise the LAN range as a subnet route, separately from the exit node ([Subnet routers: connect a LAN](subnet.md)).

## The LAN of the node that uses an exit node

Conversely, a node that uses an exit node can sometimes lose access to its own LAN (a printer, for example). To keep direct traffic to the LAN, use `--exit-node-allow-lan-access`.

Who may use an exit node is decided by `autogroup:internet` in the policy ([grants: allow traffic](../acl/grants.md)).

# Approving routes

A subnet router or an exit node is not used just because the node advertises routes. It takes effect only after a headscale administrator approves the advertised routes. The steps for the node itself are explained in [Subnet routers: connect a LAN](../client/subnet.md) and [Exit nodes: send all traffic through one node](../client/exit-node.md). This section describes the administrator's side in detail.

## Advertised routes and approved routes

`headscale nodes list-routes` prints, for each node, the advertised routes (`Available`), the approved routes (`Approved`), and the routes actually in use (`Serving (Primary)`).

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

## Approval replaces the previous set

`headscale nodes approve-routes` replaces the approved routes with the list of routes you pass. It does not add to them. To add one more route, write all the routes you have already approved as well. To remove every approval, pass an empty string.

```console
$ ip route get 192.168.1.20
192.168.1.20 dev tailscale0 table 52 src 100.64.0.1 uid 0 
    cache 
$ headscale nodes approve-routes --identifier 2 --routes ""
Node updated
$ headscale nodes list-routes
ID | Hostname | Approved | Available      | Serving (Primary)
2  | server   |          | 192.168.1.0/24 |                  
$ ip route get 192.168.1.20
192.168.1.20 via 198.51.100.1 dev eth0 src 198.51.100.10 uid 0 
    cache 
```

When you remove an approval, the route disappears from the routing table of the nodes that use it, even though the advertisement remains.

## Several nodes advertising the same route

When two subnet routers advertise the same route, headscale picks one as the primary and switches to the other if that one goes down. `node.routes.ha` in the configuration sets the interval of the liveness check (`probe_interval`, 10 seconds by default) and how long to wait for a response (`probe_timeout`, 5 seconds by default) for this redundancy. It turns on automatically when two or more nodes advertise the same route.

## Restricting with the policy

You can narrow which nodes may use the routes with the policy. Only nodes that a grants rule with `autogroup:internet` as the `dst` allows can use an exit node ([grants: allow traffic](../acl/grants.md)). To automate approval, use `autoApprovers` ([`autoApprovers`: approve routes automatically](../acl/auto-approvers.md)).

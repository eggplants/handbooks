# `autoApprovers`: approve routes automatically

Having an administrator run `headscale nodes approve-routes` every time you add a subnet router or an exit node is a chore. `autoApprovers` automatically approves the routes advertised by nodes that carry specific tags.

## Writing it in the policy

Accept, without approval, the `192.168.1.0/24` that nodes with `tag:router` advertise and the exit node that nodes with `tag:exit` offer.

```json
{
  "tagOwners": {
    "tag:router": ["alice@"],
    "tag:exit":   ["alice@"]
  },
  "autoApprovers": {
    "routes": {
      "192.168.1.0/24": ["tag:router"]
    },
    "exitNode": ["tag:exit"]
  }
}
```

`tagOwners` must name the owner of each tag. A user who is not an owner cannot apply that tag, and so the node is not covered by automatic approval.

## Joining with a tagged key

Join the node that advertises routes with an auth key that carries `tag:router`. If the key carries the tag, the node does not have to request the tag itself.

```console
$ headscale preauthkeys create --tags tag:router --reusable --expiration 24h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx --advertise-routes=192.168.1.0/24
$ headscale nodes list-routes
ID | Hostname | Approved       | Available      | Serving (Primary)
1  | server   | 192.168.1.0/24 | 192.168.1.0/24 | 192.168.1.0/24   
```

The advertised route appeared in the `Approved` column without any approval operation. headscale checks whether the tag is listed in `autoApprovers` and approves the route.

## Cautions about automatic approval

**Automatic approval gives anyone who can advertise a route the power to put it into use as well.** The wider `tagOwners` is, the easier it is for someone to take over an internal range such as `192.168.1.0/24`. Decide the ranges that `autoApprovers` approves automatically only after narrowing the users who can apply the tag.

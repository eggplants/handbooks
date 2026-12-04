# Tags: give servers a role

If you write the policy in terms of people, such as "the nodes of `alice@`", you have to rewrite the rules every time you relocate a server. You want to name servers by role, not by person. A tag is a role name attached to a node, and it starts with `tag:`, as in `tag:server` and `tag:db`.

![A personal node is owned by a person, and a tagged node is owned by a role](../images/tags.svg)

## Personal nodes and tagged nodes

Nodes in a tailnet fall into two kinds. A device owned by a person, such as a laptop or a phone, is a personal node, and in headscale its owner is that person's user. A machine managed by a team, such as a server, is a tagged node, and its owner is the special user `tagged-devices`. When you tag a node, its owner changes from a person to the tag.

## Deciding who owns a tag

Not just anyone can apply a tag. `tagOwners` in the policy decides which users may apply the tag.

```json
{
  "tagOwners": {
    "tag:server": ["alice@"]
  },
  "grants": [
    {
      "src": ["autogroup:member"],
      "dst": ["tag:server"],
      "ip":  ["8080"]
    }
  ]
}
```

## Tagging an existing node

Tag a node with `headscale nodes tag`. Make `server` (ID 2) a `tag:server` node.

```console
$ headscale nodes tag --identifier 2 --tags tag:server
Node updated
$ headscale nodes list --output json | python3 -c 'import json,sys; [print(n["name"], n["user"]["name"], n.get("tags")) for n in json.load(sys.stdin)]'
laptop alice None
server tagged-devices ['tag:server']
$ tailscale status
100.64.0.1  laptop  alice              linux  -  
100.64.0.2  server  userid:2147455555  linux  -  
```

The owner of `server` changed from `alice` to `tagged-devices`. In `tailscale status` on `laptop`, however, the owner column showed a number such as `userid:2147455555` rather than a name. You can confirm the change of owner in headscale's list. `tailscale whois` shows the tag.

```console
$ tailscale whois 100.64.0.2
Machine:
  Name:          server.example.com
  ID:            2
  Addresses:     [100.64.0.2/32 fd7a:115c:a1e0::2/128]
  Tags:          tag:server
```

**A tag that is not in `tagOwners` cannot be applied.** If you try to apply a tag that has no owner, as follows, headscale rejects it.

```console
$ headscale nodes tag --identifier 2 --tags tag:db
Error: setting tags: rpc error: code = InvalidArgument desc = requested tags [tag:db] are invalid or not permitted
```

## Tagging at join time

Tagging each server after the fact every time you create one is tedious. If you give the auth key used for joining a tag, nodes that join with that key are tagged from the start.

```console
$ headscale preauthkeys create --tags tag:server --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
```

Another way is to pass `--advertise-tags tag:server` to `tailscale up` and request the tag yourself. headscale applies the tag after checking whether the requesting user is listed in `tagOwners`.

## Turning a tagged node back into a personal node

To turn a tagged node back into a personal node, authenticate again with the tags removed. Reauthenticate with `tailscale up --advertise-tags= --force-reauth` and approve with `headscale auth register --user <user>`. All the previous tags disappear.

## Restrictions on tagged nodes

A tagged node is not allowed to use Tailscale SSH to a personal node ([`ssh` rules: who can log in as which user](ssh-rules.md)). The direction from a server into a person's device is blocked.

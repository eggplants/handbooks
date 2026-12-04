# Registering nodes: web authentication and auth keys

There are two ways to add a node to a tailnet, and you choose by the character of the node. Web authentication suits devices that people use, and auth keys suit servers that nobody operates.

## Kinds of nodes

Like Tailscale, headscale divides nodes into two kinds. A device that a person uses is a personal node, and its owner is a headscale user. A machine managed by a team, such as a server, is a tagged node, and its owner is the special user `tagged-devices` ([Tags: give servers a role](../acl/tags.md)). Either registration method can create either kind of node.

## Web authentication

When a node runs `tailscale up --login-server <headscale URL>`, a registration URL and an ID are displayed. When the administrator passes that ID to `headscale auth register` together with the user who will own the node, the node is registered. For an example run, see [Login methods](../client/login.md).

`headscale auth` also has `approve` and `reject`. They allow or reject an authentication request separately from node registration. They were not tried here.

## auth key

An auth key is a key that the administrator creates in advance. A node registers by simply presenting the key, without waiting for approval. It suits servers that are created by scripts, and containers.

```console
$ headscale users create alice
User created
$ headscale preauthkeys create --user 1 --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ headscale preauthkeys list
ID | Key/Prefix                  | Reusable | Ephemeral | Used  | Expiration          | Created             | Owner
1  | hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx*** | false    | false     | false | 2026-12-04 14:35:30 | 2026-12-04 13:35:30 | alice
```

The whole key is displayed only once, when you create it. The list shows only the beginning of the key and its state. The properties of a key are set by the flags you give when creating it.

| Flag | Description |
|---|---|
| `--user` | The owner of the nodes registered with the key |
| `--reusable` | Make the key usable any number of times. The default is once only |
| `--ephemeral` | Make the registered nodes ephemeral |
| `--expiration` | How long the key is valid. The default is 1 hour |
| `--tags` | Tag the nodes registered with the key from the start |

**A default key stops working after one use and expires after one hour.** To join several nodes with the same key, add `--reusable`.

## Ephemeral nodes

A node registered with an `--ephemeral` key becomes an ephemeral node. This feature is for throwaway nodes, such as containers that run only briefly: when the node logs out, it is deleted from headscale immediately. A node whose connection drops and does not return is deleted after `node.ephemeral.inactivity_timeout` (30 minutes by default) has passed.

```console
$ headscale preauthkeys create --user 1 --ephemeral --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ headscale nodes list --user alice
ID | Hostname | Name  | MachineKey | NodeKey | User  | Tags | IP addresses      | Ephemeral | Last seen           | Expiration | Connected | Expired
1  | phone    | phone | [1qqpJ]    | [CAh/Z] | alice |      | 100.64.0.1        | true      | 2026-12-04 13:35:32 | N/A        | online    | no     
   |          |       |            |         |       |      | fd7a:115c:a1e0::1 |           |                     |            |           |        
$ tailscale logout
$ headscale nodes list --user alice
ID | Hostname | Name | MachineKey | NodeKey | User | Tags | IP addresses | Ephemeral | Last seen | Expiration | Connected | Expired
```

## Expiring a key

`headscale preauthkeys expire` makes a key unusable. It is the response to a leaked key. Nodes that have already registered stay as they are.

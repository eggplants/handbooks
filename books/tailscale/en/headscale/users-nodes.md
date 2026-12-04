# `headscale users` / `headscale nodes`: manage users and nodes

As nodes multiply, tasks come up such as "whose device is this?" and "I want to clean up the devices nobody uses". You manage users and nodes with `headscale users` and `headscale nodes`.

## Users

A user is the unit of node ownership. `alice@` in the policy refers to this user name.

```console
$ headscale users create bob --display-name "Bob" --email bob@example.com
User created
$ headscale users list
ID | Name | Username | Email           | Created            
1  |      | alice    |                 | 2026-12-04 13:36:12
2  | Bob  | bob      | bob@example.com | 2026-12-04 13:36:24
```

`headscale users rename` changes a name, and `headscale users destroy` deletes a user. If the policy refers to the name, rewrite the policy first. If you use OIDC, the user name can take the form of an email address ([Logging in with OIDC](oidc.md)).

## Listing nodes

`headscale nodes list` prints the nodes as a table. `--user` narrows the list by owner.

```console
$ headscale nodes list --user alice
ID | Hostname | Name   | MachineKey | NodeKey | User  | Tags | IP addresses      | Ephemeral | Last seen           | Expiration | Connected | Expired
1  | laptop   | laptop | [0ebIw]    | [yva4n] | alice |      | 100.64.0.1        | false     | 2026-12-04 13:36:17 | N/A        | online    | no     
   |          |        |            |         |       |      | fd7a:115c:a1e0::1 |           |                     |            |           |        
2  | server   | server | [6brUr]    | [1FsqV] | alice |      | 100.64.0.2        | false     | 2026-12-04 13:36:22 | N/A        | online    | no     
   |          |        |            |         |       |      | fd7a:115c:a1e0::2 |           |                     |            |           |        
```

The table has many columns, so use `--output json` (or `yaml`) when a program will read it. The following example extracts only the ID, name, and owner.

```console
$ headscale nodes list --output json | python3 -c 'import json,sys; [print(n["id"], n["name"], n["user"]["name"]) for n in json.load(sys.stdin)]'
1 laptop alice
2 server alice
```

## Renaming a node

`headscale nodes rename` changes `Name`, which becomes the MagicDNS name. `Hostname`, the name the node announces from its OS, does not change.

```console
$ headscale nodes rename --identifier 2 web
Node renamed
$ tailscale status
100.64.0.1  laptop  alice  linux  -                                   
100.64.0.2  web     alice  linux  active; direct 198.51.100.20:50834  
```

From `laptop`, `server` now appears under the name `web`. It can be reached at `web.example.com`.

## Expiring a node

`headscale nodes expire` expires a node's authentication. The node drops out of the tailnet and cannot return until it authenticates again. It is the first thing to do when you lose a device.

```console
$ headscale nodes expire --identifier 2
Node expired
$ tailscale status
Logged out.
$ headscale nodes list --user alice
ID | Hostname | Name   | MachineKey | NodeKey | User  | Tags | IP addresses      | Ephemeral | Last seen           | Expiration          | Connected | Expired
1  | laptop   | laptop | [0ebIw]    | [yva4n] | alice |      | 100.64.0.1        | false     | 2026-12-04 13:36:17 | N/A                 | online    | no     
   |          |        |            |         |       |      | fd7a:115c:a1e0::1 |           |                     |                     |           |        
2  | server   | web    | [6brUr]    | [1FsqV] | alice |      | 100.64.0.2        | false     | 2026-12-04 13:36:22 | 2026-12-04 13:36:26 | offline   | yes    
   |          |        |            |         |       |      | fd7a:115c:a1e0::2 |           |                     |                     |           |        
```

An expired node stays in the list, with the time of expiry in `Expiration`, `Connected` set to `offline`, and `Expired` set to `yes`. If you set `node.expiry`, nodes reach the same state once a fixed period has passed since registration.

## Deleting a node

`headscale nodes delete` removes a node from the list. To skip the confirmation, add `--force`.

```console
$ headscale nodes delete --identifier 2 --force
Node deleted
$ headscale nodes list
ID | Hostname | Name   | MachineKey | NodeKey | User  | Tags | IP addresses      | Ephemeral | Last seen           | Expiration | Connected | Expired
1  | laptop   | laptop | [0ebIw]    | [yva4n] | alice |      | 100.64.0.1        | false     | 2026-12-04 13:36:17 | N/A        | online    | no     
   |          |        |            |         |       |      | fd7a:115c:a1e0::1 |           |                     |            |           |        
```

## Tagging a node

`headscale nodes tag` applies a tag to a node. How to use it is explained in [Tags: give servers a role](../acl/tags.md).

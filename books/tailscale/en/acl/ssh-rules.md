# `ssh` rules: who can log in as which user

Even on a node with Tailscale SSH enabled, nobody can log in unless the policy has an `ssh` rule ([`tailscale ssh`: SSH without keys](../client/ssh.md)). A rule states from which node, to which node, and as which OS user a login is allowed.

## The shape of a rule

```json
{
  "ssh": [
    {
      "action": "accept",
      "src":    ["autogroup:member"],
      "dst":    ["tag:server"],
      "users":  ["alice", "root"]
    }
  ]
}
```

| Key | Description |
|---|---|
| `action` | With `accept`, the connection goes through as is. With `check`, reauthentication is required on each connection |
| `src` | The node that logs in. Written the same way as in `grants` |
| `dst` | The node that is logged in to, such as `tag:` or `autogroup:self` |
| `users` | The OS user names on the node being logged in to. `autogroup:nonroot` means every user other than `root` |

When you make a person's node the `dst`, the basic approach is to write `autogroup:self` and allow logins only from other nodes of the same person. Tagged nodes such as servers are specified with `tag:`.

## Limiting OS users

Tag `server` with `tag:server` and write a rule that lets only `alice` log in.

```json
{
  "tagOwners": {
    "tag:server": ["alice@"]
  },
  "ssh": [
    {
      "action": "accept",
      "src":    ["autogroup:member"],
      "dst":    ["tag:server"],
      "users":  ["alice"]
    }
  ]
}
```

```console
$ tailscale ssh alice@server whoami
alice
$ tailscale ssh root@server whoami
tailscale: tailnet policy does not permit you to SSH as user "root"
Connection closed by UNKNOWN port 65535
```

Login as `alice` succeeded, and `root` was refused. A change to the policy takes effect immediately, without restarting `tailscaled`.

## Reauthentication with `action: check`

`check` verifies the person's identity once more just before the login. `checkPeriod` sets how long a verification lasts, and until it expires you can log in without reauthenticating. The flow of reauthenticating in a browser was not tried in this book's environment.

## Testing rules

headscale lets you write `tests` and `sshTests` in the policy to check, before applying it, that the rules do what you intend. Running `headscale policy check` with `--bypass-grpc-and-access-database-directly`, which opens the database directly, evaluates them.

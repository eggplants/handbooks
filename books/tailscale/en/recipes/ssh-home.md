# SSH into a home server from outside

You want to log in to your home server while you are away, but you do not want to expose port 22 on the router. Once exposed, it receives brute-force attempts from all over the world. Put the server in the tailnet and use Tailscale SSH so that only your own nodes can log in.

## Steps

Give the server a tag that expresses its role, `tag:home`, and allow SSH only from your own devices (`alice`). The policy is as follows.

```json
{
  "tagOwners": {
    "tag:home": ["alice@"]
  },
  "ssh": [
    {
      "action": "accept",
      "src":    ["alice@"],
      "dst":    ["tag:home"],
      "users":  ["alice"]
    }
  ]
}
```

Join the server with an auth key that carries `tag:home` and run it as an SSH server. Join the laptop with an ordinary key.

```console
$ headscale preauthkeys create --user 1 --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ headscale preauthkeys create --tags tag:home --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx --ssh
```

## Logging in from outside

From `laptop`, log in to the server over SSH.

```console
$ tailscale ssh alice@server hostname
server
```

Port 22 of the server is not exposed to the internet. `tailscaled` handles port 22 on the tailnet-side address, so the OS `sshd` does not have to be running.

## Variations and cautions

- To allow other users as well, add their names to `users`. If you allow `root`, administrator rights on the server go to whoever holds `alice`'s devices
- To require reauthentication on every connection, set `action` to `check` ([`ssh` rules: who can log in as which user](../acl/ssh-rules.md))
- You can also log in with the ordinary `ssh` command, as `ssh alice@server`
- If the laptop is lost, expire that node with `headscale nodes expire` ([`headscale users` / `headscale nodes`: manage users and nodes](../headscale/users-nodes.md))

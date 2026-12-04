# Show a web service only to specific people

You want to show an internal admin console or a web service under development to only a few people on your team. If you expose it publicly, anyone can open it. Decide who may see it with the policy.

## Steps

Suppose `alice`'s device (`laptop`) and `bob`'s device (`phone`) are in the tailnet, and a web service runs on port 8080 of the server. Tag the server with `tag:web` and allow port 8080 only to `alice`.

```json
{
  "tagOwners": {
    "tag:web": ["alice@"]
  },
  "grants": [
    {
      "src": ["alice@"],
      "dst": ["tag:web"],
      "ip":  ["8080"]
    }
  ]
}
```

Join the three machines, each with its owner's key. Join the server with a key that carries `tag:web`.

```console
$ headscale preauthkeys create --user 1 --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ headscale preauthkeys create --user 2 --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ headscale preauthkeys create --tags tag:web --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
```

## Checking what each side can see

From `alice`'s device, it opens.

```console
$ curl -s -m 3 http://server:8080/
Internal admin console
```

From `bob`'s device, the server does not even appear in the list of nodes in the tailnet.

```console
$ tailscale status
100.64.0.2  phone  bob  linux  -  
$ curl -s -m 3 http://server:8080/ ; echo "exit code: $?"
exit code: 6
```

## Variations and cautions

- To show it to more people, add `bob@` to `src` or bundle users with `groups` ([grants: allow traffic](../acl/grants.md))
- To expose more ports, add them to `ip`. With `*`, every port is open
- For HTTPS, `tailscale serve --https` does not work with headscale. Put something that terminates TLS in front of the service ([`tailscale serve`: expose a port to the tailnet](../client/serve.md))

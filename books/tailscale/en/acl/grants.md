# grants: allow traffic

You want a developer's laptop to reach only the web port of a server. There is no need to open the management ports as well. `grants` allows traffic by listing triples of "from whom", "to whom", and "on which port", one at a time.

## The shape of a rule

Each element of `grants` consists of `src` (the sender), `dst` (the receiver), and `ip` (the ports and protocols to allow).

```json
{
  "grants": [
    {
      "src": ["alice@"],
      "dst": ["alice@"],
      "ip":  ["8080"]
    }
  ]
}
```

You can write the following in `src` and `dst`.

| Syntax | What it refers to |
|---|---|
| `alice@` | All the nodes owned by the headscale user `alice` |
| `group:dev` | A set of users defined in `groups` |
| `tag:server` | Nodes that carry that tag ([Tags: give servers a role](tags.md)) |
| `autogroup:member` | All user-owned nodes that have no tag |
| `autogroup:self` | Allowed only in `dst`. The nodes of the same user as `src` |
| `autogroup:internet` | Allowed only in `dst`. The internet, reached through an exit node |
| `100.64.0.2` or `192.168.1.0/24` | A specific IP address or range |
| `*` | Everything |

When you write a headscale user name in `src` or `dst`, add `@` to the end of the name. For `ip`, pass a list of port numbers (`8080`), ranges (`8000-8100`), or `*` (all).

## Limiting ports

Suppose web servers run on ports 8080 and 9090 of `server`. Write a policy that allows only port 8080.

```json
{
  "grants": [
    {
      "src": ["alice@"],
      "dst": ["alice@"],
      "ip":  ["8080"]
    }
  ]
}
```

```console
$ curl -s -m 3 -o /dev/null -w "8080: %{http_code}\n" http://server:8080/
8080: 200
$ curl -s -m 3 -o /dev/null -w "9090: %{http_code}\n" http://server:9090/
9090: 000
```

Port 8080 was reachable, and port 9090 timed out. **Traffic the policy rejects is not refused; it gets no response.** From the outside, you cannot tell whether the service on the other end is down or the policy is blocking it.

## One-way rules

A `grants` rule is written in the direction from `src` to `dst`. In the rule above, both `src` and `dst` are `alice@`, so traffic passes in either direction. If the sender and the receiver are different nodes, the reverse direction does not pass. Write only a rule from `laptop` (`100.64.0.1`) to `server` (`100.64.0.2`) and check.

```json
{
  "grants": [
    {
      "src": ["100.64.0.1"],
      "dst": ["100.64.0.2"],
      "ip":  ["8080"]
    }
  ]
}
```

```console
$ curl -s -m 3 -o /dev/null -w "laptop to server: %{http_code}\n" http://server:8080/
laptop to server: 200
$ curl -s -m 3 -o /dev/null -w "server to laptop: %{http_code}\n" http://laptop:8080/
server to laptop: 000
```

## Grouping users

You can bundle users by giving a name in `groups`.

```json
{
  "groups": {
    "group:dev": ["alice@", "bob@"]
  },
  "grants": [
    {
      "src": ["group:dev"],
      "dst": ["tag:server"],
      "ip":  ["22", "8080"]
    }
  ]
}
```

## The relationship to `acls`

Before `grants`, Tailscale had a syntax called `acls`. headscale can read both. The Tailscale documentation treats `acls` as the older syntax and recommends `grants`. This book writes policies with `grants`.

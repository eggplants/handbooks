# Read `tailscale status --json` with `jq`

The table that `tailscale status` prints is meant for people to read, and cutting columns out of it is fragile. To use node information from a script, read `tailscale status --json` with `jq`.

**The format of `--json` can change between versions.** The help text carries a warning to that effect. Check the fields you use against `ipn/ipnstate/ipnstate.go` for your version.

## Checking your own state

`BackendState` is the state of `tailscaled`. `Running` means it is connected to the tailnet.

```console
$ tailscale status --json | jq -r .BackendState
Running
$ tailscale status --json | jq -r '.Self | [.HostName, (.TailscaleIPs | join(" "))] | @tsv'
laptop	100.64.0.1 fd7a:115c:a1e0::1
```

## Listing the other nodes

`Peer` is an object keyed by node key. `.[]` extracts the values.

```console
$ tailscale status --json | jq -r '.Peer[] | [.HostName, .TailscaleIPs[0], .OS, (.Online | tostring)] | @tsv'
server	100.64.0.2	linux	true
```

## Filtering by condition

Print only the nodes that are online and connected directly.

```console
$ tailscale status --json | jq -r '.Peer[] | select(.Online and .CurAddr != "") | .HostName'
server
```

`CurAddr` is the address of the direct path, and it is empty when traffic goes through DERP.

## Checking for warnings

`Health` is the array of warnings that `tailscale status` prints as `# Health check:`. If it is empty, there are no warnings.

```console
$ tailscale status --json | jq '.Health'
[]
```

In a monitoring script, treat it as abnormal when `BackendState` is not `Running` or when `Health` is not empty.

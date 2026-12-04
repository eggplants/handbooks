# The policy controls the tailnet

By default, every node that has joined a tailnet can communicate with every other node. As nodes multiply, it becomes a problem that "a developer's laptop can reach the production database". Who can reach which port on which node is decided by a file called the policy.

![The policy allows each combination of sender, receiver, and port one line at a time, and blocks any traffic that is not written down](../images/policy-rules.svg)

The control server reads the policy and distributes it to each node as a list of the traffic that node may accept. The `tailscaled` on the receiving node is what blocks traffic.

## The policy file in `headscale`

headscale takes the policy in HuJSON, the same format Tailscale uses (JSON that allows comments and trailing commas). The location of the file is specified by `policy.path` in the configuration. After you change the policy, reload headscale to apply it: with `systemctl reload headscale` for a systemd service, or by sending SIGHUP directly to the process.

```console
$ kill -HUP $(pidof headscale)
```

After writing the file, you can check its syntax with `headscale policy check` before applying it.

```console
$ headscale policy check --file /var/lib/headscale/policy.hujson
Policy is valid
$ headscale policy get
{}
```

**If no policy is loaded, all traffic is allowed.** A file that contains only `{}` does not restrict traffic either. To restrict traffic, write `grants` (or `acls`, the older syntax). To block everything, write an empty `grants`.

```json
{
  "grants": []
}
```

```console
$ tailscale status
100.64.0.1  laptop  alice  linux  -  
$ tailscale ping -c 2 server
error looking up IP of "server": lookup server on 100.100.100.100:53: no such host
```

No node can reach any other. **With an empty `grants`, nodes also disappear from each other's lists.** From this state, add policy to allow traffic one rule at a time.

This chapter covers `grants`, which allow traffic; tags, which give servers a role; SSH rules; and automatic route approval. The features headscale does not support (such as `postures`, which makes the state of a device a condition) are listed under Limitations in the `headscale` documentation.

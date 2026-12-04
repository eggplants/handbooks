# `tailscale up`: join a tailnet

A node that has only started `tailscaled` is not in any tailnet yet. Once you authenticate with `tailscale up`, the node joins the tailnet.

## Preparation: the work on the admin's side

The administrator first prepares a headscale user and a key for joining. The key is called an auth key, and with one a node can join just by presenting it, even if it cannot open a browser. `--reusable` lets one key join several nodes, and `--expiration` sets how long the key stays valid.

```console
$ headscale users create alice
User created
$ headscale preauthkeys create --user 1 --reusable --expiration 24h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
```

Users and keys are covered in detail in [Registering nodes: web authentication and auth keys](../headscale/register.md).

## Joining the tailnet

On the joining node, pass the address of the control server to `--login-server` and the key to `--auth-key`. You do not need `--login-server` when you join the service run by Tailscale Inc. Run it on `laptop` first.

```console
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
```

The command prints nothing on success. Check with `tailscale status` whether the node has joined.

```console
$ tailscale status
100.64.0.1  laptop  alice  linux  -  
```

The first row is the node itself. From the left, the columns are the IP address, the node name, the owner, the OS, and the connection state. Next, join `server` with the same key.

```console
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale status
100.64.0.2  server  alice  linux  -  
100.64.0.1  laptop  alice  linux  -  
```

`server`'s list now shows `laptop`, which joined earlier. A node's name comes from the OS hostname. To use a different name, pass `--hostname`.

## Logging in with a browser

If you run `tailscale up` alone, without an auth key, it prints a URL for logging in. The command keeps waiting until you open the URL in a browser and finish authenticating. With the SaaS this is the standard method. With headscale you can open the URL too, but the administrator approves the node with the `headscale` command ([Registering nodes: web authentication and auth keys](../headscale/register.md)).

**When you add a setting to `tailscale up`, you must restate every setting you have already specified.** To change only part of the configuration, use `tailscale set` ([`tailscale up` / `tailscale set`: change settings](../client/up-set.md)).

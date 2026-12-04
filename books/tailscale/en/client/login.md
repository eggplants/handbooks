# Login methods

How you can add a node to a tailnet depends on what the control server allows. With headscale you can use two methods: an auth key, and approval with the `headscale` command. The SaaS adds a third, logging in to an external account in a browser.

![With an auth key, a node presents the key and joins at once; with web authentication, it waits for an administrator's approval](../images/login-flow.svg)

## Joining with an auth key

An auth key suits nodes that no person operates: servers, containers, and devices created by scripts. The administrator creates a key in headscale and hands it to the node. How to use it is described in [`tailscale up`: join a tailnet](../basics/up.md). The kinds of key (whether it can be reused, its expiry, whether it creates an ephemeral node, and whether it carries a tag) are explained in [Registering nodes: web authentication and auth keys](../headscale/register.md).

## Joining with web authentication

If you pass only `--login-server` without a key, `tailscale up` prints a registration URL and waits. The following example was run on `phone`, which was not yet in the tailnet. The command does not exit until the node is approved.

```console
$ tailscale up --login-server http://hs:8080

To authenticate, visit:

	http://hs:8080/register/hskey-authreq-xxxxxxxxxxxxxxxxxxxxxxxx
```

The end of the URL is the ID of this registration request. With the SaaS you open the URL in a browser and log in, but with headscale an administrator approves the request by specifying the ID.

```console
$ headscale auth register --user alice --auth-id hskey-authreq-xxxxxxxxxxxxxxxxxxxxxxxx
Node phone registered
$ tailscale status
100.64.0.1  phone  alice  linux  -  
```

The approved `phone` joined the tailnet as a node of `alice`. **`tailscale up` prints the registration URL only once, when `tailscaled` starts the registration.** Stopping `tailscale up` and running it again sometimes left it waiting without printing a URL. In that case, try `tailscale up --force-reauth`, or delete the state of `tailscaled` and start over.

## `tailscale logout` and `tailscale login`

`tailscale logout` expires the node's key and leaves the tailnet. Unlike `tailscale down`, it erases the login result, so you must authenticate again to return.

```console
$ tailscale logout
$ tailscale status
Logged out.
```

`tailscale login` is the command that only logs in; unlike `up`, it does not change the connection settings. You can pass `--login-server` and `--auth-key` to `tailscale login` as well.

## `tailscale switch`: switch accounts

One node can stay logged in to several tailnets (accounts) and switch between them. `tailscale switch --list` shows the list, and `tailscale switch <ID>` switches.

```console
$ tailscale switch --list
ID    Tailnet  Account
64f9  hs       alice*
```

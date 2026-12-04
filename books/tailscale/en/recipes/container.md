# Add a container to a tailnet

You want to make an application that runs in Docker a node in the tailnet. Tailscale distributes an official image (`tailscale/tailscale`). The image reads environment variables, starts `tailscaled`, and joins the tailnet.

## Steps

If the container is disposable, make the auth key it uses `--ephemeral`. The node then does not remain in the list after the container is gone ([Registering nodes: web authentication and auth keys](../headscale/register.md)).

```console
$ headscale preauthkeys create --user 1 --ephemeral --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
```

Pass the key in the environment variable `TS_AUTHKEY` and the node name in `TS_HOSTNAME`. Because the node connects to headscale, specify the arguments to pass to `tailscale up` in `TS_EXTRA_ARGS`.

```console
$ docker run -d --name app --network internet --ip 198.51.100.30 --add-host hs:198.51.100.2 -e TS_AUTHKEY=hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx -e TS_HOSTNAME=app -e TS_EXTRA_ARGS=--login-server=http://hs:8080 -e TS_STATE_DIR=/var/lib/tailscale tailscale/tailscale:v1.104.7
6c7202c8a7ccbdcf912f231409ac2071618f2aaa2b98e1bae7f6e145fb4b50bf
$ docker exec app tailscale --socket=/tmp/tailscaled.sock status
100.64.0.1  app  alice  linux  -  
```

The container from the image runs in userspace mode (without TUN) by default, so it needs neither `--cap-add` nor `/dev/net/tun`. For the `tailscale` command, pass the socket location (`/tmp/tailscaled.sock`) with `--socket`.

## Environment variables

The main environment variables that the image reads are as follows.

| Variable | Description |
|---|---|
| `TS_AUTHKEY` | The auth key used to log in. If it starts with `file:`, it is the path of a file containing the key |
| `TS_HOSTNAME` | The node name |
| `TS_EXTRA_ARGS` | Arguments passed to `tailscale up` |
| `TS_TAILSCALED_EXTRA_ARGS` | Arguments passed to `tailscaled` |
| `TS_STATE_DIR` | The directory for state. Make it a volume to keep it when the container is recreated |
| `TS_USERSPACE` | Run in userspace mode. Enabled by default |
| `TS_ROUTES` | The subnet routes to advertise |
| `TS_ACCEPT_DNS` | Use the tailnet's DNS settings |
| `TS_SOCKS5_SERVER` | The listen address of the SOCKS5 proxy |
| `TS_AUTH_ONCE` | Log in only when not already logged in. By default, the container logs in again at every start |

## Variations and cautions

- **If you do not make the state directory a volume, the container registers as a new node every time it is recreated.** That is fine for an ephemeral node. If you do not want the IP address to change, make it a volume and set `TS_AUTH_ONCE=true`
- To send the application container's traffic out to the tailnet, share the same network namespace (`--network container:<name>`) or use `TS_SOCKS5_SERVER`
- In Docker Compose, write the `tailscale` container and the application container as a pair

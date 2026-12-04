# `tailscale serve`: expose a port to the tailnet

You want to show a development server on your machine to a colleague or another device. `tailscale serve` shows it only to nodes in the tailnet, without any router configuration or temporary public URL.

## Exposing a local service

Expose the web server running on port 3000 of `server` on port 8000 of the tailnet. `--bg` keeps the service exposed after the command exits, and `--http` specifies the port to expose and HTTP as the protocol.

```console
$ tailscale serve --bg --http=8000 3000
Available within your tailnet:

http://server.example.com:8000/
|-- proxy http://127.0.0.1:3000

Serve started and running in the background.
To disable the proxy, run: tailscale serve --http=8000 off
$ curl -s http://server:8000/
hello from server
```

From another node, `laptop`, the service was reachable by the name and port of `server`. `tailscale serve status` shows what is currently exposed.

```console
$ tailscale serve status
http://server:8000 (tailnet only)
http://server.example.com:8000 (tailnet only)
|-- / proxy http://127.0.0.1:3000
```

## Exposing a directory

If you pass a path as the argument, it serves the files in that directory.

```console
$ tailscale serve --bg --http=8001 /home/alice/www
Available within your tailnet:

http://server.example.com:8001/
|-- path  /home/alice/www

Serve started and running in the background.
To disable the proxy, run: tailscale serve --http=8001 off
$ curl -s http://server:8001/
hello from server
```

## Forwarding a TCP port

For traffic other than HTTP, `--tcp` forwards the whole port.

```console
$ tailscale serve --bg --tcp=2222 tcp://localhost:3000
Available within your tailnet:

|-- tcp://server.example.com:2222
|-- tcp://100.64.0.2:2222
|-- tcp://[fd7a:115c:a1e0::2]:2222
|--> tcp://localhost:3000

Serve started and running in the background.
To disable the proxy, run: tailscale serve --tcp=2222 off
```

## Stopping the exposure

To stop one, add `off` to the end of the same command. `tailscale serve reset` stops them all.

```console
$ tailscale serve --http=8001 off
$ tailscale serve reset
$ tailscale serve status
No serve config
```

## HTTPS does not work with `headscale`

`tailscale serve` uses HTTPS by default and gets its TLS certificate from the control server. headscale does not issue certificates, so using `--https` fails with an error saying the feature cannot be enabled. In the following example, the client tried to query the feature over HTTPS and failed because it could not reach port 443 on `hs`.

```console
$ tailscale serve --bg --https=443 3000
error enabling https feature: error 500 Internal Server Error: Post "https://unused/machine/feature/query": all connection attempts failed (HTTP: TLS forced: no port 80 dialed, HTTPS: dial tcp 198.51.100.2:443: connect: connection refused): 
```

If you need HTTPS, expose the service with `--http` and put a separate TLS terminator in front of it. `tailscale funnel`, which exposes a service to the internet, also assumes HTTPS and does not work with headscale ([Features that do not work with `headscale`](saas-only.md)).

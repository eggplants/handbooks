# Restricting access: bind address and CORS

From a `curl` that had no password, port 8788 of ARTEX was used as a proxy. A `GET` to the target `acme-shop` on the verification network went straight through and returned `200`, and one unfamiliar row was added to the Traffic list. Nothing anywhere showed who had connected.

```console
$ curl -s -x http://127.0.0.1:8788 -o /dev/null -w '%{http_code}\n' http://acme-shop:8080/
200
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/traffic?size=1' \
    | jq -c '.exchanges[] | {id, method, host, status, ts}'
{"id":"1796858686-0023","method":"GET","host":"acme-shop","status":200,"ts":"2026-12-09T23:24:46Z"}
```

In the verification environment, a container that forwards ports was placed in between, so the host-side port was 18788. With the official Compose, it would be `127.0.0.1:8788`. ARTEX asks for an ID and a password only on the screen and the API at port 8787, and port 8788 is open to anyone who can reach it.

## There are three entrances

| Entrance | Default exposure | What guards it |
|---|---|---|
| Port 8787 | Only the host's `127.0.0.1` | The screen and the API. JWT. Before the first setup, the setup token |
| Port 8788 | Only the host's `127.0.0.1` | The proxy that records traffic. **Nothing guards it** |
| PostgreSQL | Not exposed | The connection DSN (user name and password) |

The Compose definition publishes port 8787 as `${ARTEX_BIND:-127.0.0.1}:8787:8787` and port 8788 as `127.0.0.1:8788:8788`. Even if you change `ARTEX_BIND`, only port 8787 can be moved. PostgreSQL's port has no publish setting. This book's `docker run` example also published only port 8787, on `127.0.0.1` ([Installing ARTEX](../intro/install.md)).

## `-addr` and the first-setup warning

ARTEX's listening addresses are decided by startup options.

| Option | Default | What it does |
|---|---|---|
| `-addr` | `127.0.0.1:8787` | The listening address of the screen and the API. By default, it can be reached only from the same machine. To expose it to other hosts, write `:8787` |
| `-proxy` | `127.0.0.1:8788` | The listening address of the proxy that records traffic. If you make it empty, recording is not used |
| `-data` | `data/` next to the executable | The data directory |

The Docker image starts with `-addr :8787 -proxy :8788` inside the container (`CMD`). How the ports are shown outside the container is decided by `docker run -p` or Compose's `ports`. If you change the listening address inside the container to `127.0.0.1`, even the published ports can no longer be reached.

When the administrator's password has not been set yet and the listening address is not limited to inside this machine, a warning appears in the startup log.

```console
$ docker logs artex 2>&1 | grep 'warning'
2026/12/09 23:20:16 [auth] warning: the admin password has not been set yet and the server is bound to ":8787", so other hosts can connect. Initialisation still requires the setup token, but do not expose this port to external networks until initial setup is complete (default 127.0.0.1:8787)
```

The warning appears when the password is not set and `-addr` is neither `localhost` nor a loopback IP (`127.0.0.1`, `[::1]`). `:8787` and `0.0.0.0:8787` also mean all interfaces, so they trigger the warning. The listening address inside the container is `:8787` from the start, so under Docker this line always appears before the first setup. Read this line as a signal to review the host-side publishing. Until you finish the first setup, do not use `ARTEX_BIND=0.0.0.0` or `-p 8787:8787`. After you set the password, this warning no longer appears.

## The proxy at port 8788

The recording proxy receives the agents' traffic and records it. The same port is open in the same way to parties that are not agents. As in the example above, a request from a party that set `HTTP_PROXY` to port 8788 goes out from ARTEX to the target, the response comes back, and the exchange remains in Traffic. This is so even when the "Traffic Capture" switch is off: in the verification environment, with the switch off, a request sent to port 8788 from the host added one record (`enabled` in `/api/traffic` stayed `false`). The switch only decides whether agents use the proxy, and the proxy records everything that reaches it from startup. A party that can reach port 8788 can use the network visible from ARTEX as a stepping stone.

- Do not publish port 8788 on `0.0.0.0`. Keep Compose's default `127.0.0.1:8788:8788`.
- Do not put untrusted containers on the same Docker network as ARTEX. Containers on the same network can connect directly to `artex:8788`, regardless of port publishing. In the verification environment too, another container (`acme-shop`) got `200` with `curl -x http://artex:8788`.
- If you do not use recording, start ARTEX with `-proxy ''`. Under Docker, the arguments replace the whole `CMD`, so pass both: `-addr :8787 -proxy ''`. With `-proxy ''` alone, `-addr` falls back to the default `127.0.0.1:8787` and the published port is unreachable. The listener on port 8788 disappears, and `/api/traffic` returns `{"enabled":false,"exchanges":[]}`. In that state, the "Traffic Capture" switch in the settings could still be turned on, and `traffic_capture` also became `true`, but `enabled` in `/api/traffic` stayed `false`.

## CORS

`/api/` is restricted by an allowlist against being called from browsers of other origins. The screen that ARTEX embeds calls the API from the same origin, so it does not need to be in the list. The list is for the development screen that `dev.sh` starts (`http://localhost:5173`) and for setups that put only the screen on a different host.

The list is written, comma-separated, in the environment variable `ARTEX_CORS_ORIGINS`. If it is not set, only `http://localhost:5173` and `http://127.0.0.1:5173` are allowed. If you set it, this default list is replaced. `*` allows all origins.

| Setting | `http://localhost:5173` | `https://ui.example.com` | `http://evil.example` |
|---|---|---|---|
| Not set | Allowed | Denied | Denied |
| `https://ui.example.com` | Denied | Allowed | Denied |
| `*` | Allowed | Allowed | Allowed |

Whether an origin is allowed is told by whether the response's `Access-Control-Allow-Origin` returns that origin. When the same `GET` is sent, from an origin that is not allowed, to an ARTEX that was left unset, only `Vary: Origin` comes back.

```console
$ curl -s -D - -o /dev/null -H 'Origin: http://localhost:5173' http://127.0.0.1:8787/api/health | grep -i '^access-control-allow-origin'
Access-Control-Allow-Origin: http://localhost:5173
$ curl -s -D - -o /dev/null -H 'Origin: http://evil.example' http://127.0.0.1:8787/api/health | grep -ci '^access-control-allow-origin'
0
```

According to a comment in the source, `*` used to be returned to every origin. Because of that, another web page that the operator had opened could send `POST /api/auth/init` to an ARTEX that had not been initialized and read the token from the response. The current allowlist closes this path.

CORS is a promise that browsers keep. `curl` and scripts are not subject to this restriction. What decides who can call the API is the JWT and the listening address.

## Put it behind a reverse proxy

When you want to publish ARTEX over HTTPS, put a reverse proxy such as nginx in front of it. The form that the README recommends opens only port 443 to the outside and keeps port 8787 inside. The screen and the live stream come back from port 8787 on the same origin, so nothing needs to be added on the screen side. The configuration below is the README's example with an `X-Forwarded-For` line added.

```nginx
server {
    listen 443 ssl;
    server_name your.domain.example;
    # ssl_certificate / ssl_certificate_key ...

    location / {
        proxy_pass http://127.0.0.1:8787;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-For $remote_addr;

        proxy_buffering off;
        proxy_cache off;
        proxy_read_timeout 3600s;
        proxy_http_version 1.1;
        proxy_set_header Connection "";
    }
}
```

In the verification, the TLS lines were removed, the listener was port 80, and `proxy_pass` pointed at ARTEX's container name. The README says to turn off buffering because, if the live stream (SSE) accumulates in a buffer, it no longer reaches the browser. With nginx, ARTEX attaches `X-Accel-Buffering: no` to the stream's responses, so even when `proxy_buffering off` was removed, the keep-alive lines every 20 seconds still arrived. A different reverse proxy that does not look at this header, however, must be set to turn buffering off.

### Every connection looks the same

When counting failed logins, the connection source is decided only by the TCP peer's address. `X-Forwarded-For` can be written freely by the client, so it is not used for counting. Behind a reverse proxy, every client is counted as the proxy's address. If one person keeps making mistakes, other people's correct logins are blocked too.

The next experiment placed an nginx container, `rp`, on the same network in front of a separately started ARTEX (whose password was decided at startup with `ARTEX_ADMIN_PASSWORD`). Read `docker logs artex` in the text as that ARTEX's container.

```console
$ for i in 1 2 3 4 5; do curl -s -o /dev/null -w '%{http_code} ' -X POST -H 'Content-Type: application/json' \
    http://rp/api/auth/login -d '{"username":"ARTEX","password":"wrong-password"}'; done
401 401 401 401 401
$ curl -s -w ' [%{http_code}]\n' -X POST -H 'Content-Type: application/json' \
    http://rp/api/auth/login -d '{"username":"ARTEX","password":"lab-password-2"}'
{"error":"Too many failed attempts. Try again later"}
 [429]
```

The first `for` was sent from inside ARTEX's container, through the proxy `rp`. The second was a login with the correct password sent from another container (`acme-shop`), and it also got `429`. Sent directly to ARTEX's port 8787 from the same container, without going through the proxy, the login got `200` and succeeded. The cooldown starts at 30 seconds after 5 failures, doubles with each further failure, and tops out at 10 minutes.

ARTEX puts `X-Forwarded-For` only in the log lines. Check the real client behind the proxy in the log.

```console
$ docker logs artex 2>&1 | grep 'login failed' | tail -2
2026/12/09 23:22:20 [auth] login failed (client=172.19.0.15:55816 (X-Forwarded-For: 172.19.0.14))
2026/12/09 23:22:21 [auth] login failed (client=172.19.0.15:55828 (X-Forwarded-For: 172.19.0.14))
```

The value of `client=` is the proxy's address (the TCP peer), and the part in parentheses is the real source that the proxy attached. In the nginx configuration, `X-Forwarded-For` is overwritten with `$remote_addr` so that a client cannot insert a fake value.

### Tokens remain in the access log

The screen receives the live stream with the browser's `EventSource`. An `EventSource` cannot carry headers, so the screen attaches the token (JWT) to the URL as `?token=`. This comes from the source's `sseUrl` and the server side's `extractToken`. The token is valid for 7 days. nginx's default log format records the URL, including the query string, as it is, so the token remains in the log. Do not share the access log with others. To invalidate a token, change the password. The signing key is tied to the password's hash, so every token issued before the change becomes unusable ([When you forget the password](password.md)).

## What to know

- Finish the first setup before exposing ARTEX to the outside. An ARTEX without a password becomes one that is set up first by whoever knows the setup token.
- Do not publish port 8788. Keep untrusted containers on the same network away from it, too.
- If you expose the screen to the outside, put it behind an HTTPS reverse proxy and overwrite `X-Forwarded-For`.
- Behind a proxy, the login limit becomes one shared limit for everyone.
- Set `ARTEX_CORS_ORIGINS` only when you put the screen on a different origin. The embedded screen does not need it. Do not use `*`.

# Build a closed lab with `docker network create --internal`

Where ARTEX sends traffic is decided by the LLM. If the model mixes up one URL, a tool heads for that URL. A task's constraints are only sentences added to the prompt ([Creating a task: goals, scope, constraints](../tasks/create.md)). Asset blocking works only at the entrance of asset registration and plan creation ([Asset blocking: exclude targets you must not touch](../assets/blocking.md)). The rules that stop tool runs ([Intercept rules: stop a tool run and check it](../safety/intercept-rules.md)) are also judgments made inside ARTEX. None of them closes the route that traffic takes. Without relying on judgment, you can say that nothing goes outside only when you have closed the route itself.

A network made with Docker's `--internal` has no route to the outside. If you put ARTEX, the database, the target, and the model inside it, whatever ARTEX does, the traffic stays inside. The examples in this book that ran ARTEX were run in a closed environment of this shape.

![A diagram of the closed lab. Inside the internal network artex-lab are ARTEX, the stub LLM, PostgreSQL, and the target acme-shop. The host's 127.0.0.1:8787 reaches ARTEX's port 8787 through gw (nginx). The internal network has no route to the internet, and it cannot reach an external model's API, GitHub, or DNS](../images/isolated-lab.svg)

The behavior was confirmed with Docker 29.10.1 in rootless mode. With rootful Docker, details of the output may differ.

The image `artex:0.3.15-global.1` used below is the one built from `Dockerfile.local` in [Installing ARTEX](../intro/install.md).

## Create a closed network

```console
$ docker network create --internal artex-lab > /dev/null
$ docker network inspect -f '{{.Internal}}' artex-lab
true
```

A container connected to this network cannot resolve outside names and cannot reach outside IP addresses. Internal peers can be reached by name. This was checked with `curl` from ARTEX's image.

```console
$ docker run --rm --network artex-lab --entrypoint curl \
    artex:0.3.15-global.1 -sS -m 5 https://example.com
curl: (6) Could not resolve host: example.com
$ docker run --rm --network artex-lab --entrypoint curl \
    artex:0.3.15-global.1 -sS -m 5 http://1.1.1.1/
curl: (7) Failed to connect to 1.1.1.1 port 80 after 0 ms: Couldn't connect to server
```

Both name resolution and the connection to an IP address failed. In ARTEX's log, a name-resolution failure looks like `lookup api.github.com on 127.0.0.11:53: server misbehaving`. `127.0.0.11` is the name-resolution endpoint that Docker puts in every container.

## Place the target

The target is a small server that only returns static pages. It has no planted vulnerabilities. ARTEX's image has Python 3, so the same image is borrowed to run it. No new image is needed.

```python
"""A fictional shop for tests. Static pages only."""
from http.server import BaseHTTPRequestHandler as Base
from http.server import ThreadingHTTPServer

HTML = "text/html"
PAGES = {
    "/": (HTML, "<h1>Acme Shop</h1><a href=/about>About</a>"),
    "/about": (HTML, "<p>A fictional store for testing.</p>"),
    "/robots.txt": ("text/plain", "User-agent: *\nDisallow:\n"),
}

class Handler(Base):
    def do_GET(self):
        path = self.path.split("?")[0]
        kind, body = PAGES.get(path, (None, None))
        if body is None:
            self.send_error(404)
            return
        data = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        print(self.address_string(), fmt % args, flush=True)

ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
```

In the working directory, create `lab/` and `data/`. Put this file in `lab/` as `target.py`. Put the stub (`stub_llm.py` and `script.py`) in the same `lab/`. How to write it is in [Check the screens and the flow without a model](stub-llm.md). `data/` is where ARTEX's working files are kept.

```console
$ mkdir lab data
```

## Start four containers

Start them in this order: database, target, stub, ARTEX. Each `docker run` prints one line with the container ID and returns.

```console
$ docker run -d --name pg --network artex-lab \
    -e POSTGRES_USER=artex -e POSTGRES_PASSWORD=labpass \
    -e POSTGRES_DB=artex \
    -v artex-pgdata:/var/lib/postgresql/data postgres:16-alpine
```

```console
$ docker run -d --name acme-shop --network artex-lab \
    -v "$PWD/lab:/lab:ro" --entrypoint python3 \
    artex:0.3.15-global.1 /lab/target.py
```

```console
$ docker run -d --name llm --network artex-lab \
    -v "$PWD/lab:/lab" --entrypoint python3 \
    artex:0.3.15-global.1 /lab/stub_llm.py
```

`lab/` is handed to the target read-only (`:ro`), and to the stub writable. This is because the stub writes a record of requests to `lab/requests.jsonl`.

ARTEX is given the database connection (`ARTEX_PG_DSN`) and the connection to the stub through environment variables. `ARTEX_LLM_STREAM=false` is a setting for the stub, which does not answer streaming. The value of `OPENAI_API_KEY` can be a fake string, because the stub does not check it. `ARTEX_ADMIN_PASSWORD` is a throwaway password that skips the first-setup screen. It is read only when the password has not yet been saved in the database, so changing the value on the second and later starts has no effect. The value is visible with `docker inspect`, so this is a method for a verification environment only.

```console
$ docker run -d --name artex --network artex-lab \
    -v "$PWD/data:/app/data" \
    -e 'ARTEX_PG_DSN=postgres://artex:labpass@pg/artex?sslmode=disable' \
    -e ARTEX_ADMIN_PASSWORD=lab-password-1 \
    -e ARTEX_LLM_PROVIDER=openai \
    -e ARTEX_LLM_BASE_URL=http://llm:9000/v1 \
    -e ARTEX_LLM_MODEL=stub-model \
    -e OPENAI_API_KEY=sk-stub-not-a-real-key \
    -e ARTEX_LLM_STREAM=false \
    artex:0.3.15-global.1
```

Startup takes a few seconds. Check it in the log.

```console
$ docker logs artex 2>&1 | grep -E 'initialised|listening'
2026/12/10 00:24:32 [auth] initialised the admin password from environment variable ARTEX_ADMIN_PASSWORD (username ARTEX)
2026/12/10 00:24:32 ARTEX 0.3.15-global.1 backend listening on :8787 (data=/app/data, workers=3)
```

## Open the screen from the host

ARTEX is connected only to the internal network. Even if you publish with `-p`, the host cannot reach it. `-p` is accepted without an error, but it does not work. This was tried with the target's container.

```console
$ docker run -d --name probe --network artex-lab \
    -p 127.0.0.1:19080:8080 -v "$PWD/lab:/lab:ro" \
    --entrypoint python3 artex:0.3.15-global.1 \
    /lab/target.py > /dev/null
$ curl -sS -m 5 http://127.0.0.1:19080/
curl: (7) Failed to connect to 127.0.0.1 port 19080 after 0 ms: Could not connect to server
$ docker port probe
$ docker rm -f probe > /dev/null
```

`docker port` displayed nothing.

So a relay container, `gw`, is placed. `gw` is connected to both the default bridge and the internal network. The host's `-p` is received on the bridge side, and the traffic is relayed over TCP to the ARTEX on the inside. nginx's `stream` is used for the relay. Save the following as `gw.conf` in the working directory.

```nginx
events {}
stream {
  server {
    listen 8787;
    proxy_pass artex:8787;
  }
}
```

The order of startup needs care. nginx looks up the name `artex` at startup. If it starts before it is connected to the internal network, the name cannot be resolved, and it exits.

```console
$ docker run -d --name gw -p 127.0.0.1:8787:8787 \
    -v "$PWD/gw.conf:/etc/nginx/nginx.conf:ro" \
    nginx:alpine > /dev/null
$ docker logs gw 2>&1 | grep emerg | tail -n 1
nginx: [emerg] host not found in upstream "artex" in /etc/nginx/nginx.conf:5
$ docker ps -a --filter name=gw --format '{{.Status}}'
Exited (1) 3 seconds ago
$ docker rm -f gw > /dev/null
```

Create it first (`docker create`), connect it to the internal network, and then start it.

```console
$ docker create --name gw -p 127.0.0.1:8787:8787 \
    -v "$PWD/gw.conf:/etc/nginx/nginx.conf:ro" nginx:alpine
$ docker network connect artex-lab gw
$ docker start gw
```

Once it is connected, the host's port 8787 reaches ARTEX.

```console
$ curl -s http://127.0.0.1:8787/api/health
{"ok":true,"service":"artex","version":"0.3.15-global.1"}
```

Open `http://127.0.0.1:8787` in a browser, and the screen appears. For the login, the user name is `ARTEX`, and the password is the value you passed in `ARTEX_ADMIN_PASSWORD`. How to use ARTEX from the API is in [Create a task from the API with `curl` and `jq`](api-task.md).

Only port 8787, the screen and the API, is relayed. Port 8788, the recording proxy, is not needed if you only use the screen.

## Check that it is closed

Even after `gw` is placed, ARTEX cannot get out. `gw` is an nginx that relays only port 8787 to ARTEX, and it forwards no other traffic. Check it from inside ARTEX's container.

```console
$ docker exec artex curl -sS -m 5 https://api.github.com
curl: (6) Could not resolve host: api.github.com
$ docker exec artex curl -sS -m 5 http://1.1.1.1/
curl: (7) Failed to connect to 1.1.1.1 port 80 after 0 ms: Couldn't connect to server
$ docker exec artex curl -sS -m 5 -o /dev/null \
    -w '%{http_code}\n' http://acme-shop:8080/
200
$ docker exec artex curl -sS -m 5 http://llm:9000/v1/models
{"object": "list", "data": [{"id": "stub-model", "object": "model"}]}
```

Nothing outside is reachable, and the target and the stub are. You can also check that ARTEX is not connected to any other network.

```console
$ docker inspect -f \
    '{{range $k,$v := .NetworkSettings.Networks}}{{$k}} {{end}}' artex
artex-lab
```

`gw` is connected to both `artex-lab` and `bridge`. That is the one bridge that was intended.

## Clean up

```console
$ docker rm -f gw artex llm acme-shop pg > /dev/null
$ docker network rm artex-lab > /dev/null
```

The database volume `artex-pgdata`, `data/`, `lab/`, and `gw.conf` remain. To delete them, run `docker volume rm artex-pgdata` and delete the directories separately.

## The limits of a closed environment

`--internal` closes only the outward route of the containers connected to that network.

- If you connect another network to ARTEX's container (`docker network connect`), that route opens. Starting it with `--network host` does not keep it closed either.
- Containers on the same internal network can communicate freely with each other. Placing the target and ARTEX on the same network is intended, but ARTEX's tools can also reach `pg` and `llm` over the network.
- The worker's tools (`nmap` and `curl`) run inside the same container as ARTEX, so they have only the same routes.
- An external LLM API cannot be reached. Put the model on the same network ([Connect an OpenAI-compatible local model](local-llm.md)).
- The update check (the query to GitHub) fails. The screen only shows an error and keeps running ([Updating: self-update and rollback](../ops/update.md)).
- What is outside the containers does not change. The routes to other containers on the host, or to other networks, have nothing to do with this network.

## What to know

- A network made with `docker network create --internal` has no route to the outside. Both name resolution and connection to an IP address fail.
- On an internal network, `-p` is accepted but does not work. To be reachable from the host, you need a relay container that is also connected to the default bridge.
- Start an nginx relay after connecting it to the internal network. If it starts before it is connected, the name cannot be resolved, and it exits.
- Connect ARTEX's container only to the internal network. If you connect another network, it is no longer a closed environment.
- What closes is only the outward route. ARTEX reaches the targets, the database, and the model on the inside as it is.

# Ports and files

Look at `/app` in ARTEX's container, and besides the executable you see `data`, `skills`, and `jwt.key`. ARTEX listens on two ports, and only one of them is protected by a password. This page puts the ports, the outbound traffic, and the files on one sheet.

```console
$ docker exec artex ls -A /app
artex
data
jwt.key
skills
start.sh
```

## Ports

| Port | What listens | Default listen address | Protection |
|---|---|---|---|
| 8787 | The screen and the API | The executable listens on `127.0.0.1:8787`, and the Docker image on `:8787` (`-addr`) | JWT. Before first-time setup, the setup token |
| 8788 | The proxy that records traffic | The executable listens on `127.0.0.1:8788`, and the Docker image on `:8788` (`-proxy`). If it is emptied, the proxy is not used | None |
| 5432 | PostgreSQL | The official Compose file does not publish it on the host | The user name and the password in the DSN |

The official Compose file publishes port 8787 on `${ARTEX_BIND:-127.0.0.1}:8787` and port 8788 on `127.0.0.1:8788`. Inside the container, both listen on all addresses, so how they are exposed outside the container is decided by `-p` or `ports`. How to change what ARTEX listens on, and a caution about port 8788, are in [Restricting access: bind address and CORS](../ops/network.md).

There are three startup options.

| Option | Default | What it does |
|---|---|---|
| `-addr` | `127.0.0.1:8787` | The listen address for the screen and the API |
| `-proxy` | `127.0.0.1:8788` | The listen address for the proxy that records traffic. If it is emptied, recording is not used |
| `-data` | `data/` next to the executable | The data directory |

The Docker image starts with `/app/start.sh -addr :8787 -proxy :8788`. `start.sh` looks at ARTEX's exit code. If it is 0, the script ends. If it is 75, it restarts immediately. For any other abnormal exit, it restarts after an interval that doubles from 1 second up to a maximum of 60 seconds (according to the script's comments).

## Outbound traffic

The traffic that ARTEX itself initiates is listed by destination. Traffic to targets is decided by the tools, so it is treated separately ([What ARTEX leaves on a target](../defense/traces.md)).

| Destination | When | Observation in this book |
|---|---|---|
| The LLM's Base URL | When an agent runs | Traffic to the stub was observed |
| `api.github.com` (HTTPS) | When the screen is opened (if the cache has expired); whenever "Check for updates" is pressed; and when an update is run (which may also contact `github.com`, `objects.githubusercontent.com`, `release-assets.githubusercontent.com`, and `raw.githubusercontent.com`) | The name lookup was observed. The traffic itself could not get out, so it was not observed |
| `html.duckduckgo.com` (HTTPS) | When web search is turned on with `ddgs` and used | The destination was confirmed from the failure message of "Search Test" |
| Notification destinations | When a finding becomes a target of notification | Observed on a local listener |
| MCP servers | When MCP is enabled. The destination of an HTTP server is set by you | A STDIO MCP runs inside ARTEX's container |
| Public DNS resolvers (Cloudflare, Google, Quad9, OpenDNS) | When automatic asset enrichment runs | Did not run in this version |
| Global proxy | When it is set. Traffic to targets passes through it | Not run |

## Inside `/app`

| Path | Contents |
|---|---|
| `/app/artex` | The executable |
| `/app/start.sh` | The startup script. It restarts by the exit-code rules above |
| `/app/data/` | The data. It is a `VOLUME` |
| `/app/skills/` | Skills: the bundled ones and the ones made on the screen |
| `/app/jwt.key` | The key that signs login tokens. 32 bytes, with permission 600 |

The image does not contain `config.json`. To use it, put it next to the executable, or point to its location with `ARTEX_CONFIG`. Only three things can be written in `config.json`.

| Key | Contents |
|---|---|
| `database` | The PostgreSQL connection. Write either one `dsn` or the items `host`, `port`, `user`, `password`, `dbname`, and `sslmode`. When `dsn` is not empty, the items are ignored |
| `skill_dir` | The skills directory |
| `language` | The default output language (`en`, `ko`, `zh`, or `es`) |

`ARTEX_PG_DSN`, `ARTEX_SKILL_DIR`, and `ARTEX_LANG` each take priority over the corresponding key in this file ([Environment variables](env.md)).

## Inside `data/`

In the verification environment's container, `/app/data` held the following directories.

| Directory | Contents |
|---|---|
| `tasks/` | A working location for each task |
| `sessions/` | A working location for each Chat conversation |
| `transcripts/` | The record of the agents' exchanges |
| `traffic/` | The traffic records. `_index/index.sqlite` holds the index and the bodies up to 256 KiB. Large bodies go in `_blobs/`. `_ca/` holds the CA for recording |
| `evidence/` | Copies of the traffic tied to findings |
| `archives/tasks/` | Archived tasks (`.tar.zst`) |
| `noa/` | The place for the raw compression output, created only when the experimental noa is on. It did not exist in the verification environment (according to the source) |
| `drafts/` | The place for files attached in "New task". The path remains in the task's description. It did not exist in the verification environment |
| `.tools/` | Temporary files of `script`-type custom tools |
| `.delete-staging/` | A place used temporarily while a task is being deleted |

`traffic/_ca/` has `mitmproxy-ca-cert.pem` and `mitmproxy-ca-cert.cer` (the certificates) and `mitmproxy-ca.pem` (the private key). In the verification environment, the private key file had a permission that anyone can read (644). A detailed explanation of the contents is in [Workspace: work with the working files](../system/workspace.md), and what to keep and how to restore it are in [Data and backups](../ops/backup.md).

## What to know

- Only port 8787 is protected. Port 8788 is open to everyone who can reach it.
- Whenever the screen is opened and the cache has expired, ARTEX resolves the host name `api.github.com`. This is visible at the host's egress.
- The container runs as `root`. The owner of `data/` and `jwt.key` is also `root`, and `jwt.key` had permission 600 while the CA's private key had 644.
- `jwt.key` is outside `data/`. If you mount only `data/`, login tokens become invalid when the container is recreated.
- What you should keep is PostgreSQL, `data/`, and `skills/`. `jwt.key` is recreated if it is lost.

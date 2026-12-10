# Installing ARTEX

There are four ways to install ARTEX: run the official image with Docker Compose, build the image from source, run the distributed binary directly, or leave it to the installation script. Whichever you start with, the steps after startup are the same.

The examples in this book were run on an image built from source. The official image `ghcr.io/jiwoochris/artex-global` is a binary published by a third party, and it was not pulled for the verification in this book. The upstream Docker Hub image `autumn27/artex` has been taken down, so the `docker compose up -d` procedure works only with a Compose file that points to the global edition's image.

## Docker Compose

Clone the repository and check out the version that this book covers. Copy `.env.example` to `.env` and change `POSTGRES_PASSWORD`.

```console
$ git clone https://github.com/jiwoochris/artex-global.git
$ cd artex-global
$ git checkout v0.3.15-global.1
$ cp .env.example .env
```

In `.env`, `ARTEX_TAG` defaults to `latest`. To pin it to the same version as this book, write `ARTEX_TAG=v0.3.15-global.1`. `docker compose config --images` shows which images would start, without pulling them.

```console
$ docker compose config --images
ghcr.io/jiwoochris/artex-global:v0.3.15-global.1
postgres:16-alpine
```

After checking, start it.

```console
$ docker compose up -d
```

Compose starts two containers, PostgreSQL 16 and ARTEX. The screen and API on port 8787 and the proxy on port 8788 are published only on the host's 127.0.0.1. To connect directly from another machine, write `ARTEX_BIND=0.0.0.0` in `.env`, but finish the first-time setup before that. The reason is in [Restricting access: bind address and CORS](../ops/network.md). The repository's `data/` and `skills/` are mounted at the container's `/app/data` and `/app/skills`, so they survive when you re-create the container.

## Build the image from source

You can build the same thing yourself instead of using the official image. The repository's `Dockerfile` only runs `COPY` on a precompiled binary and is meant for running, so it cannot be built as it is. Put the following three-stage build, which compiles the screen and the Go binary from source, at the top of the repository as `Dockerfile.local`.

```dockerfile
# syntax=docker/dockerfile:1
FROM node:22-bookworm AS web
WORKDIR /src/web
COPY web/package.json web/package-lock.json ./
RUN npm ci --include=dev --no-audit --no-fund
COPY web/ ./
RUN npm run build:static

FROM golang:1.26-bookworm AS gobuild
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN rm -rf server/webui/dist && mkdir -p server/webui/dist
COPY --from=web /src/web/out/ server/webui/dist/
RUN CGO_ENABLED=0 go build -tags embedui \
    -ldflags "-s -w -buildid= -X main.version=0.3.15-global.1" \
    -o /out/artex ./cmd/artex

FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates ripgrep curl wget vim git jq unzip \
      dnsutils iputils-ping netcat-openbsd inetutils-telnet whois nmap \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=gobuild /out/artex /app/artex
COPY start.sh /app/start.sh
COPY skills/ /app/skills/
RUN chmod +x /app/artex /app/start.sh
VOLUME ["/app/data"]
EXPOSE 8787 8788
ENTRYPOINT ["/app/start.sh"]
CMD ["-addr", ":8787", "-proxy", ":8788"]
```

This build leaves out two things that the official `Dockerfile` installs: Node.js 20 and Playwright (an MCP server and a CLI that drive a browser, plus Chromium). If you need a tool that uses a browser, add the corresponding `RUN` lines from the official `Dockerfile`.

```console
$ docker build -f Dockerfile.local -t artex:0.3.15-global.1 .
...
#30 naming to docker.io/library/artex:0.3.15-global.1 done
#30 unpacking to docker.io/library/artex:0.3.15-global.1
#30 unpacking to docker.io/library/artex:0.3.15-global.1 2.3s done
#30 DONE 10.5s
```

The image came to 531 MB. The build needs `-tags embedui`. Without it, the screen is not embedded and you get a binary with the API only.

Start PostgreSQL and ARTEX on the same network. The `data/` directory of `-v "$PWD/data:/app/data"` holds the tasks' working files, the traffic records (including the CA certificate and the SQLite index), and the records of the agents' conversations.

```console
$ docker network create artex-net
$ docker run -d --name pg --network artex-net \
    -e POSTGRES_USER=artex -e POSTGRES_PASSWORD=change-me -e POSTGRES_DB=artex \
    -v artex-pgdata:/var/lib/postgresql/data postgres:16-alpine
$ docker run -d --name artex --network artex-net -p 127.0.0.1:8787:8787 \
    -e ARTEX_PG_DSN='postgres://artex:change-me@pg:5432/artex?sslmode=disable' \
    -v "$PWD/data:/app/data" artex:0.3.15-global.1
```

Specify the PostgreSQL to connect to with a DSN (`ARTEX_PG_DSN`) or with the `database` item of `config.json`. If you specify neither, startup fails.

## Run the distributed binary directly

From the release page, get the zip for your OS and CPU together with `SHA256SUMS`, check the checksum, and then extract the zip.

```console
$ sha256sum -c SHA256SUMS --ignore-missing
$ unzip artex-0.3.15-global.1-linux-amd64.zip
$ cd artex-0.3.15-global.1-linux-amd64
```

The zip contains the `artex` binary, `start.sh` for starting it (`start.bat` on Windows), `skills/`, `config.example.json`, and `README.md`. Copy `config.example.json` to `config.json` and change the connection target in `database`. If you want to use the bundled `skills/`, delete the `skill_dir` line or leave it empty (the value in the example file, `/opt/artex/skills`, is a path inside the container). `config.json` accepts only three items: `database`, `skill_dir`, and `language`. You set the LLM on the screen or with environment variables. The example `port` in `database` is 5433, not 5432, so change it to match your PostgreSQL.

```console
$ cp config.example.json config.json
$ ./start.sh
```

Start ARTEX with `start.sh` rather than running `artex` directly. `start.sh` looks at the exit code when `artex` ends. On 0 it stops, on 75 it restarts immediately for an update or a rollback, and on anything else it restarts after a backoff. Updating from the screen depends on this restart, so if you run `artex` directly, it is not restarted after an update.

To build only the Go binary from source, build the screen first and embed it.

```console
$ cd web && npm ci && npm run build:static && cd ..
$ rm -rf server/webui/dist && mkdir -p server/webui/dist
$ cp -a web/out/. server/webui/dist/
$ CGO_ENABLED=0 go build -tags embedui -o artex ./cmd/artex
```

If `NODE_ENV=production` is set in your shell, `npm ci` skips the development dependencies, and the screen build fails with `Cannot find module '@tailwindcss/postcss'`. Use `npm ci --include=dev`.

## The installation script

`install.sh` first has you choose between running everything in Docker and compiling and running locally. On the Docker path (and on the local path, when you choose to start PostgreSQL in Docker), it checks whether Docker and Docker Compose are present. If it does not find them on Linux, it asks for confirmation, runs the script at `https://get.docker.com` to install Docker, and adds your user to the `docker` group with `sudo`. On macOS, it tells you to install Docker Desktop and exits.

If you choose to run everything in Docker, it creates `.env` if it does not exist yet, asks for the PostgreSQL password (it generates a random one if you leave it blank) and an Anthropic API key (it can be left blank), pulls the image, and starts it. An existing `.env` is used as it is, with no questions. If you choose to compile and run locally, you choose between using an existing PostgreSQL and starting one in Docker, and it writes the connection target to `config.json`. If Go is not installed, it stops there. It does not check the Go version, but 1.26 or later is required. If Go is installed, it builds a binary with the screen embedded when `npm` is present and a binary with the API only when it is not, and starts `./artex` directly. It does not go through `start.sh`, so ARTEX is not restarted after an update from the screen. The prompts are in Korean. The script installs Docker on the host and uses `sudo`, so this book did not run it.

## Check that it started

When ARTEX starts, the log shows the setup token and the listening line. The token value is hidden here. If you started it with Compose, use `docker compose logs artex` instead of `docker logs artex`.

```console
$ docker logs artex 2>&1 | grep -E 'Setup token:|backend listening'
2026/12/09 20:30:48 [auth] the admin password has not been set yet. Setup token: XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
2026/12/09 20:30:48 ARTEX 0.3.15-global.1 backend listening on :8787 (data=/app/data, workers=3)
```

Open `http://127.0.0.1:8787` in a browser, and the first-time setup screen appears. Continue with [First-time setup: set the administrator password](../basics/setup.md).

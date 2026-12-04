# Using `mise` in Docker images

A Dockerfile also states the tool version: `FROM node:24` and `node = "24"` in `mise.toml`. If the image build reads `mise.toml` too, the tools in your development, CI, and production images all come from the same config.

## The official images

mise images are published at `ghcr.io/jdx/mise` and, on Docker Hub, `jdxcode/mise`. They support `linux/amd64` and `linux/arm64`.

| Image | Example tag | Contents |
|---|---|---|
| scratch | `2026.11.14` | Only a statically linked `mise` executable and CA certificates. There is no shell. Use it to copy the executable into another image |
| Debian slim | `2026.11.14-debian` | Debian 13 with `mise`, `ca-certificates`, `curl`, and `git` installed. Build on top of this one |

Neither image contains any tools. `MISE_DATA_DIR` and `MISE_CONFIG_DIR` are set to `/mise`, and `/mise/shims` is on `PATH`.

## Building an image with the project's tools

Turn the `~/src/hello` from [Basic usage](../basics/README.md) into an image. First, create a lockfile that includes the image's platform.

```console
$ mise lock --platform linux-x64,linux-arm64
```

The `Dockerfile` looks like this.

```dockerfile
FROM ghcr.io/jdx/mise:2026.11.14-debian
WORKDIR /app
COPY mise.toml mise.lock ./
RUN mise trust && mise install --locked
COPY . .
CMD ["mise", "run", "test"]
```

It copies only the config files first, which makes `mise install` a separate layer. This way, even if you change the source code, the tool installation is reused from the cache. The tools layer is rebuilt only when you change `mise.toml` or `mise.lock`.

`mise trust` trusts the config that was copied in. This `mise.toml` has `[env]`, so it is not loaded unless it is trusted.

Build it and run it.

```console
$ docker build -q -t hello . >/dev/null && echo built
built
$ docker run --rm hello mise exec -- node --version
v24.22.3
$ docker run --rm hello
[test] $ node --test
✔ greet (0.653737ms)
ℹ tests 1
ℹ suites 0
ℹ pass 1
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 58.167103
```

Inside the image too, the tools are installed as `mise.toml` specifies.

```console
$ docker run --rm hello mise ls
node     24.22.3  /app/mise.toml  24
ripgrep  16.0.0   /app/mise.toml  latest
```

## Running commands in a container

Inside a container, you do not use shell integration, because programs started by `CMD` or `ENTRYPOINT` do not go through an interactive shell. There are two ways.

- Go through `mise exec --` or `mise run`. The environment variables from `[env]` are set as well. The `CMD` above uses this method.
- Use shims. The official images put `/mise/shims` on `PATH`, so if you write `CMD ["node", "server.js"]`, the shim picks the version from `mise.toml`.

## What to leave out of the build

`COPY . .` puts everything in the directory into the image. To keep out files such as `mise.local.toml`, which contain overrides that are yours alone or secret values, list them in `.dockerignore`.

```text
mise.local.toml
mise.*.local.toml
.git
```

## Adding `mise` to your own image

When the base image is already fixed, copy only the executable from the scratch image. Only the executable is copied, so you provide the CA certificates and the mise directory settings yourself.

```dockerfile
FROM debian:13-slim
COPY --from=ghcr.io/jdx/mise:2026.11.14 /usr/local/bin/mise /usr/local/bin/mise
RUN apt-get update \
    && apt-get -y --no-install-recommends install ca-certificates git \
    && rm -rf /var/lib/apt/lists/*
ENV MISE_DATA_DIR="/mise"
ENV MISE_CONFIG_DIR="/mise"
ENV MISE_CACHE_DIR="/mise/cache"
ENV PATH="/mise/shims:$PATH"
WORKDIR /app
COPY mise.toml ./
RUN mise trust && mise install
COPY . .
```

This second `Dockerfile` is based on an example in the official documentation, and this book did not build it.

# Building a Docker image

You want to build an image that runs only `@acme/cli` from the `acme` workspace. If dependencies are downloaded again every time the source changes, builds become slow. And you do not want the image to contain apps or development tools that `@acme/cli` does not use.

Two pnpm commands together solve both problems. `pnpm fetch` reads only the lockfile and fetches the dependencies into the store, so if you run it before copying the source, Docker's layer cache stays valid until the lockfile changes. `pnpm deploy` extracts just one project and its dependencies ([`pnpm deploy`: extract a single project](../workspace/deploy.md)).

```dockerfile
# Dockerfile
FROM ghcr.io/pnpm/pnpm:12.23.0 AS base
RUN pnpm runtime set node 24.22.3 -g
WORKDIR /app

FROM base AS build
COPY pnpm-lock.yaml pnpm-workspace.yaml ./
RUN pnpm fetch
COPY . .
RUN pnpm install --offline --frozen-lockfile
RUN pnpm -r build
RUN pnpm --filter @acme/cli --prod deploy /out/cli

FROM base AS cli
WORKDIR /srv/cli
COPY --from=build /out/cli .
ENTRYPOINT ["node", "index.js"]
```

```text
# .dockerignore
node_modules
.git
```

Each stage does the following.

1. `base`: starts from pnpm's official image, `ghcr.io/pnpm/pnpm`. The image contains pnpm and `node-gyp`, which is used to build native addons, but it does not contain Node.js. `pnpm runtime set node -g` installs the Node.js you use.
2. `build`: copies only the lockfile and `pnpm-workspace.yaml` and runs `pnpm fetch`. It then copies the source and assembles `node_modules` with `--offline`, without going out to the network. After building, it extracts `@acme/cli` into `/out/cli` with `pnpm deploy`.
3. `cli`: copies only the extracted `/out/cli`. The other projects in the workspace and the `devDependencies` do not come along.

Copy `pnpm-workspace.yaml` before `pnpm fetch`. Besides the workspace patterns, settings such as `allowBuilds` and `overrides` live there, so if you forget to copy it, the result of the installation may change or fail. If you use `pnpm patch`, copy the `patches` directory at the same point.

Build the image and run it. The build log is long, so it is omitted here.

```console
$ docker build -t acme-cli --target cli .
$ docker run --rm acme-cli bob
[acme] hello, bob
$ docker run --rm --entrypoint ls acme-cli -A /srv/cli /srv/cli/node_modules
/srv/cli:
index.js
node_modules
package.json
pnpm-lock.yaml
pnpm-workspace.yaml

/srv/cli/node_modules:
.modules.yaml
.pnpm
.pnpm-workspace-state-v1.json
@acme
debug
```

The `node_modules` in the image contains only `@acme/greet`, `@acme/logger`, and `debug`, which `@acme/cli` uses.

## Image tags and Node.js

`ghcr.io/pnpm/pnpm` has tags for an exact version, such as `12.23.0`, and tags that follow the newest release of a major version, such as `12`. Images based on Alpine Linux get `-alpine` (`12-alpine`). With an exact-version tag, the contents do not change from build to build.

Instead of passing the Node.js version with `pnpm runtime set`, you can write it in `devEngines.runtime` in `package.json` ([`devEngines.runtime`: pin the Node.js version](../versions/runtime.md)). Then `pnpm install` installs the Node.js version that is written there, so you do not need to put a Node.js version in the Dockerfile.

If you use a Node.js image of your own choosing (`node:24-slim`, for example), copy pnpm into it.

```dockerfile
FROM node:24-slim
COPY --from=ghcr.io/pnpm/pnpm:12.23.0 /opt/pnpm /opt/pnpm
RUN for bin in pnpm pn pnpx pnx; do ln -s "/opt/pnpm/$bin" "/usr/local/bin/$bin"; done
```

`/opt/pnpm` holds `node-gyp`, which builds native addons, as well as the pnpm executable, so copy the whole directory. When you copy into an Alpine Linux image, copy from the musl image, such as `12.23.0-alpine`.

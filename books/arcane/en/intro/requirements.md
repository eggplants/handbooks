# System requirements

This book ran the manager and the agent on Linux Docker hosts. Executables for macOS exist too, but they were not tested.

## OS and CPU

The container images (`ghcr.io/getarcaneapp/manager` and `ghcr.io/getarcaneapp/agent`) are built for the following four CPU architectures. `docker pull` picks the one that matches the host's CPU.

- `linux/amd64`
- `linux/arm64`
- `linux/arm/v7`
- `linux/riscv64`

Executables for running without containers are also distributed on the GitHub releases page.

| Executable | Linux | macOS |
|---|---|---|
| `arcane` (manager), `arcane-agent` | `amd64`, `arm64`, `armv7`, `386`, `riscv64` | `amd64`, `arm64` |
| `arcane-cli` | `amd64`, `arm64`, `armv7`, `386`, `riscv64` | `arm64` only |

No executables for Windows are distributed.

## Docker

The manager talks to the Docker daemon of its own host through the Docker socket (`/var/run/docker.sock` on Linux). The host needs only Docker Engine. Arcane embeds the Compose library (`docker/compose`) to start Compose projects, so the host does not need the `docker compose` plugin (confirmed in the source; not tested on a host without the plugin). The manager's image does not even contain `ls`.

```console
$ docker run --rm --entrypoint ls ghcr.io/getarcaneapp/manager:v3.2.1
docker: Error response from daemon: failed to create task for container: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: exec: "ls": executable file not found in $PATH

Run 'docker run --help' for more information
```

When the manager connects to the daemon, it negotiates the API version with the daemon and re-checks it periodically. The interval is set by the `dockerClientRefreshInterval` setting (default: 5 minutes). The setting's name in the interface was not checked.

## Port

The manager listens on port `3552`. It accepts the interface, the API, and agent connections on this one port. You can change it with `ARCANE_PORT`.

## Where data is stored

The manager stores settings, users, project information, and more in a database. By default this is a SQLite file created at `/app/data` in the container. You can switch to an external Postgres ([Store data in Postgres](install.md#store-data-in-postgres)). The secret values it stores are encrypted with the key set in `ARCANE_ENCRYPTION_KEY`. You decide this key when you install.

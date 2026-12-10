# Installing Arcane

Installing Arcane takes only an encryption key, a `compose.yaml`, and a start. You are adding one more container, the manager, to a Docker host.

## Run with Docker Compose

### Create an encryption key

The manager encrypts the secret values it stores in the database with the key set in `ARCANE_ENCRYPTION_KEY`. `ARCANE_ENVIRONMENT` defaults to `production`, and in that mode the manager does not start without this variable ([Environment variable reference](../appendix/env.md)). The manager image includes a command that generates a key.

```console
$ docker run --rm ghcr.io/getarcaneapp/manager:v3.2.1 ./arcane generate secret
BASE64
------
ARCANE_ENCRYPTION_KEY=3dBAq/onmbLjiXmK4Um0gOFj39V3r9i0Ec9tXKRINW0=
```

The third line, which starts with `ARCANE_ENCRYPTION_KEY=`, is already in a form you can write to `.env`. Create a directory for the Compose files and save that line in `.env`.

```console
$ mkdir -p ~/arcane/projects
$ cd ~/arcane
$ docker run --rm ghcr.io/getarcaneapp/manager:v3.2.1 ./arcane generate secret | grep ^ARCANE_ENCRYPTION_KEY > .env
$ cut -c1-30 .env
ARCANE_ENCRYPTION_KEY=xD89KfnD
```

If you lose the key, you can no longer read the encrypted values. Back up `.env`, and keep it where nobody else can see it.

If you start the manager without passing the key, it stops with a `panic`.

```console
$ docker run --rm ghcr.io/getarcaneapp/manager:v3.2.1 ./arcane 2>&1 | grep panic
panic: ENCRYPTION_KEY is required outside the development environment
```

A key passed as a passphrase must be at least 32 characters. A shorter one stops the manager while it loads the configuration.

```console
$ docker run --rm -e ARCANE_ENCRYPTION_KEY=short ghcr.io/getarcaneapp/manager:v3.2.1 ./arcane 2>&1
2026/12/09 23:23:18 ERROR Failed to run Arcane error="load configuration: ARCANE_ENCRYPTION_KEY passphrase must be at least 32 characters in production (or use a hex:/base64: encoded 32-byte key)"
```

### Write `compose.yaml`

```yaml
services:
  arcane:
    image: ghcr.io/getarcaneapp/manager:v3.2.1
    container_name: arcane
    ports:
      - "3552:3552"
    environment:
      - ARCANE_ENCRYPTION_KEY=${ARCANE_ENCRYPTION_KEY}
      - ARCANE_PROJECTS_DIRECTORY=/home/alice/arcane/projects
      - ARCANE_APP_URL=http://localhost:3552
      - PUID=1000
      - PGID=1000
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - arcane-data:/app/data
      - /home/alice/arcane/projects:/home/alice/arcane/projects
    cgroup: host
    restart: unless-stopped

volumes:
  arcane-data:
```

Compose reads `${ARCANE_ENCRYPTION_KEY}` from the `.env` in the same directory. The main settings are:

| Setting | Description |
|---|---|
| `image` | The manager's image. Pin the version in the tag, as in `v3.2.1`. With `latest`, the version changes every time you run `docker compose pull` |
| `ports` | The port for the interface and the API. Use `3552` |
| `ARCANE_ENCRYPTION_KEY` | The key that encrypts secret values |
| `ARCANE_PROJECTS_DIRECTORY` | The directory where Compose projects live. See the next section |
| `ARCANE_APP_URL` | The URL at which you open Arcane in a browser. When Arcane sits behind a reverse proxy, use the URL as seen from outside |
| `PUID` / `PGID` | The owner of the files the manager creates. Use the values that `id -u` and `id -g` return on the host. The [later section](#set-file-ownership-with-puid-and-pgid) explains why |
| `/var/run/docker.sock` | The Docker socket. The manager needs it to operate this host's Docker |
| `arcane-data` | A named volume that holds the manager's data (`/app/data`) |
| `cgroup: host` | Lets the manager reliably find its own container. It is used by operations that act on the manager's own container, such as upgrading from the interface |

`ARCANE_APP_URL` is used for passkey registration, for checking the origin of WebSocket connections from the browser, and for the connection URL given to agents (confirmed in the source; the only thing tested is the URL that goes into an agent's enrollment token). It is also used for the OIDC redirect URI, but only as a fallback when the URI cannot be determined from the request headers ([Single sign-on with OIDC](../access/oidc.md)). If you do not set it, the URL is `http://localhost:` followed by the port number.

### Start it and check

```console
$ docker compose up -d
 Volume arcane_arcane-data Creating
 Network arcane_default Creating
 Volume arcane_arcane-data Created
 Network arcane_default Created
 Container arcane Creating
 Container arcane Created
 Container arcane Starting
 Container arcane Started
$ docker compose ps
NAME      IMAGE                                 COMMAND      SERVICE   CREATED                  STATUS                  PORTS
arcane    ghcr.io/getarcaneapp/manager:v3.2.1   "./arcane"   arcane    Less than a second ago   Up Less than a second   0.0.0.0:3552->3552/tcp, [::]:3552->3552/tcp
$ curl -s localhost:3552/api/health
{"$schema":"http://localhost:3552/api/api/schemas/HealthResponse.json","status":"UP"}
```

If `UP` comes back, the manager is running. Open <http://localhost:3552> in a browser to see the login screen. [First login and the administrator password](first-login.md) explains how to log in.

On the first start, the log shows the database being created and the first administrator being created.

```console
$ docker compose logs arcane | sed -n '1,14p'
arcane  | Dec 09 23:23:20.328 INF Arcane is starting... version=3.2.1
arcane  | Dec 09 23:23:20.329 INF Lowered Go GC target without a cgroup memory limit gcPercent=50
arcane  | Dec 09 23:23:20.329 INF Arcane Identity Configuration puid=1000 pgid=1000
arcane  | Dec 09 23:23:20.333 INF Resolved database migration state provider=sqlite currentVersion=0 requiredVersion=128
arcane  | Dec 09 23:23:20.406 INF Database migrations completed successfully provider=sqlite targetVersion=128
arcane  | Dec 09 23:23:20.407 INF Database initialized successfully
arcane  | Dec 09 23:23:20.413 INF Loaded environment settings count=2
arcane  | Dec 09 23:23:20.414 INF Checking for orphaned volume helper containers from previous runs
arcane  | Dec 09 23:23:20.429 INF Orphaned volume helper cleanup completed removedCount=0
arcane  | Dec 09 23:23:20.429 INF Encrypted stored sensitive settings count=0
arcane  | Dec 09 23:23:20.435 INF created local environment record id=0
arcane  | Dec 09 23:23:20.528 INF 👑 Default admin user created!
arcane  | Dec 09 23:23:20.528 INF 🔑 Default admin username username=arcane
arcane  | Dec 09 23:23:20.528 INF 🔑 Default admin password was generated and written to a file file=data/initial-admin-password
```

## Where projects live and the mount path

In `compose.yaml`, `/home/alice/arcane/projects` is mounted at the same path on the host and in the container. Use this layout as the baseline.

Arcane reads a project's Compose file from inside its own container and tells the Docker daemon to create the containers. The daemon runs on the host, so when a Compose file says `./html:/usr/share/nginx/html`, `./html` is interpreted as a path on the host. If the path the manager sees is the same as the host path, a relative-path mount points to the same place from either side.

It also works if the mount target differs from the host path. For example, suppose you mount the host's `/home/alice/p4` at `/srv/projects` in the container and write `ARCANE_PROJECTS_DIRECTORY=/srv/projects`. Arcane inspects its own container's mounts, translates the container's `/srv/projects/demo/site` to the host's `/home/alice/p4/demo/site`, and then asks the daemon for the mount. If this translation cannot be done automatically, write both paths in `ARCANE_PROJECTS_DIRECTORY` in the form `<container-path>:<host-path>` (when the translation fails, and whether this form works, were not tested).

```yaml
    environment:
      - ARCANE_PROJECTS_DIRECTORY=/srv/projects:/home/alice/p4
    volumes:
      - /home/alice/p4:/srv/projects
```

If you do not set `ARCANE_PROJECTS_DIRECTORY`, it is `/app/data/projects`. That location is inside the data volume (`arcane_arcane-data`, which has the Compose project name `arcane` in front), so removing the volume with `docker volume rm` also deletes the project files.

## Set file ownership with `PUID` and `PGID`

The manager's container first starts as root to prepare, and then switches to a low-privilege user. The environment variables `PUID` and `PGID` set the user ID and group ID to switch to. If you do not set them, both are `65532`. The files the manager creates (the database in `/app/data` and the project files) are owned by this ID.

If you create the directory for projects as an ordinary user on the host, that user owns it.

```console
$ id -u
1000
$ ls -ld ~/arcane/projects
drwxr-xr-x    5 alice    alice         4096 Dec  9 23:21 /home/alice/arcane/projects
```

Suppose you create another directory, `/home/alice/p5`, the same way as a host user, and run the manager without `PUID`, so it stays at `65532`. The manager cannot write there. When you try to create a project, it refuses as follows:

```text
failed to create project directory: /home/alice/p5/demo5: create directory "/demo5": mkdirat demo5: permission denied (projects directory /home/alice/p5 must be writable by uid 65532)
```

With `PUID=1000` and `PGID=1000` passed, a project could be created in the same directory. If you want to edit the project files by hand as a host user, also specify that user's ID.

```yaml
    environment:
      - PUID=1000
      - PGID=1000
```

Arcane matches the group of the Docker socket automatically (confirmed in the source; not tested).

## Run the executable directly

You can also run the executable from the releases page without a container. Put a file with a name like `arcane_linux_amd64` in place as `arcane` and make it executable. Everything needed, including the interface, is in a single file. Run it as a user who can access the host's Docker socket.

```console
$ cd ~/bin-test
$ ./arcane version
Arcane version: 3.2.1
Git revision: e48ad82dc0ff0531e909bf86006a251b4112b416
Go version: go1.27.4
OS/Arch: linux/amd64
```

You pass settings through environment variables. The same variables as for the container work. Here the port is `3560` so that it does not collide with the manager that is already running.

```console
$ ARCANE_PORT=3560 ARCANE_ENCRYPTION_KEY=$(cut -d= -f2- ~/arcane/.env) ARCANE_PROJECTS_DIRECTORY=$HOME/bin-test/projects ./arcane > arcane.log 2>&1 & echo $! > arcane.pid
$ sleep 5; curl -s localhost:3560/api/health
{"$schema":"http://localhost:3560/api/api/schemas/HealthResponse.json","status":"UP"}
$ ls data
arcane.db
arcane.db-shm
arcane.db-wal
arcane.francis.db
arcane.francis.db-shm
arcane.francis.db-wal
initial-admin-password
```

The database and the password file are created in `data/` in the directory where you ran it. `arcane.db` is the SQLite database, and the files with `-shm` and `-wal` are SQLite's auxiliary files. `arcane.francis.db` appears to be a database named after an internal component that the source calls Francis, but its role was not checked. To stop the manager, end the process.

```console
$ kill $(cat arcane.pid)
```

## Store data in Postgres

If you pass a Postgres URL in `ARCANE_DATABASE_URL`, Arcane stores its data in Postgres instead of SQLite. The following Compose file starts a Postgres container and a manager that connects to it. With `depends_on` and the Postgres `healthcheck`, the manager starts only after the database begins accepting connections. For `.env`, copy `~/arcane/.env` to `~/arcane-pg`.

```yaml
services:
  db:
    image: postgres:19-alpine
    environment:
      - POSTGRES_USER=arcane
      - POSTGRES_PASSWORD=arcane-db-pass
      - POSTGRES_DB=arcane
    volumes:
      - db-data:/var/lib/postgresql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U arcane"]
      interval: 3s
      retries: 10

  arcane:
    image: ghcr.io/getarcaneapp/manager:v3.2.1
    ports:
      - "3573:3552"
    environment:
      - ARCANE_ENCRYPTION_KEY=${ARCANE_ENCRYPTION_KEY}
      - ARCANE_DATABASE_URL=postgres://arcane:arcane-db-pass@db:5432/arcane?sslmode=disable
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
    depends_on:
      db:
        condition: service_healthy

volumes:
  db-data:
```

```console
$ cd ~/arcane-pg
$ docker compose up -d
 Network arcane-pg_default Creating
 Volume arcane-pg_db-data Creating
 Volume arcane-pg_db-data Created
 Network arcane-pg_default Created
 Container arcane-pg-db-1 Creating
 Container arcane-pg-db-1 Created
 Container arcane-pg-arcane-1 Creating
 Container arcane-pg-arcane-1 Created
 Container arcane-pg-db-1 Starting
 Container arcane-pg-db-1 Started
 Container arcane-pg-db-1 Waiting
 Container arcane-pg-db-1 Healthy
 Container arcane-pg-arcane-1 Starting
 Container arcane-pg-arcane-1 Started
$ docker compose logs arcane | grep "migration state"
arcane-1  | Dec 09 23:23:35.654 INF Resolved database migration state provider=postgres currentVersion=0 requiredVersion=128
```

`provider=postgres` in the log shows that the database is Postgres.

## Health check

For a health check you can use `arcane health`, which is in the image. On success it prints nothing and the exit code is 0.

```console
$ docker exec arcane ./arcane health; echo "exit code: $?"
exit code: 0
```

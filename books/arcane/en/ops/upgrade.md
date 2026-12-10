# Upgrade Arcane

"Update available" appeared at the lower left of the screen. Arcane is telling you that a new version of itself has been released. Unlike updating other containers, this update replaces the running manager's container itself. While it is being replaced, the screen is unavailable (the length was not measured).

## Check whether an update exists

Run a 3.2.0 manager on another port (3560) to try it. `-c` is a configuration file that points to this manager.

```console
$ arcane-cli -c ~/old.yml version

  Arcane CLI
  Version            3.2.1
  Revision           e48ad82dc0ff0531e909bf86006a251b4112b416

  Arcane Server
  Version            v3.2.0
  Revision           09c40482a9470cff5c87978ba7400ddbf260aedd

  Download at: https://github.com/getarcaneapp/arcane/releases/tag/v3.3.0

  Update available! New version: v3.3.0
$ arcane-cli -c ~/old.yml system upgrade --check --agent 0

  Upgrade Check
  Can Upgrade        true
  Message            System can be upgraded
```

`version` prints a notice about the new version at the end. 3.3.0 was released after 3.2.1. This book targets 3.2.1, so the update example goes from 3.2.0 to 3.2.1.

"Can Upgrade" in `system upgrade --check` shows whether this manager can replace itself. Replacing needs the Docker socket. If the socket is not mounted in the manager's container, or if it runs outside a Docker container, the value is `false` and the reason is shown (not tested).

## Run the upgrade

Run it from "Update available" on screen, or use the CLI's `system upgrade`. Both replace Arcane with the latest of the releases. That means the latest release at the time you press it. At the time of writing this book, it was 3.3.0, which was not tested. This book confirmed only up to 3.2.1. When you want to choose the version to switch to, pass `targetVersion` to the API.

```console
$ curl -s -X POST -H "X-API-Key: $(cat ~/old.key)" -H 'Content-Type: application/json' -d '{"targetVersion":"v3.2.1"}' localhost:3560/api/agents/0/system/upgrade | jq -r '.data.message'
Upgrade initiated successfully. A new container is being created and will replace this one shortly.
$ docker ps -a --filter name=arcane-old --format '{{.Names}}\t{{.Image}}\t{{.Status}}' | sed -E 's/-[0-9]{10,}//'
arcane-old	ghcr.io/getarcaneapp/manager:v3.2.1	Up Less than a second
arcane-old-upgrader	ghcr.io/getarcaneapp/manager:v3.2.1	Up 2 seconds
arcane-old-old	ghcr.io/getarcaneapp/manager:v3.2.0	Exited (0) Less than a second ago
$ arcane-cli -c ~/old.yml version | grep -E 'Server|Version'
  Version            3.2.1
  Arcane Server
  Version            v3.2.1

  Update available! New version: v3.3.0
$ docker ps -a --filter name=arcane-old --format '{{.Names}}\t{{.Image}}\t{{.Status}}'
arcane-old	ghcr.io/getarcaneapp/manager:v3.2.1	Up 30 seconds
$ arcane-cli -c ~/old.yml admin api-keys list --json | jq -r '(if type=="object" then (.data // .) else . end)[].name'
before-upgrade
Static Admin API Key
```

Arcane pulls the image of the new version and starts the container that carries out the update (`arcane-old-upgrader-…`) from that image. This container renames the old manager's container and stops it (`arcane-old-old-…`), then recreates a container with the same name and the same settings from the new image. The data volume is carried over as it is. The API key `before-upgrade`, created before the update, is also in the list after the update. When it finishes, both the container that carried out the update and the old container are gone, and only `arcane-old` remains.

![Replacing the manager. The old container is renamed and stopped, and a container with the same name is created from the new image. The container that carries out the update starts from the new image](../images/ops-upgrade.svg)

## Change `image` in `compose.yaml` to the new version

What Arcane replaces is the running container. The `image` in a `compose.yaml` that is outside Arcane's management is not rewritten. That is what was tried here. If the manager's `compose.yaml` is a project that Arcane manages, Arcane also rewrites `image` (confirmed in the source; not tested).

```console
$ grep image: ~/arcane-old/compose.yaml
    image: ghcr.io/getarcaneapp/manager:v3.2.0
$ cd ~/arcane-old && docker compose up -d
 Container arcane-old Recreate
 Container arcane-old Recreated
 Container arcane-old Starting
 Container arcane-old Started
$ docker logs arcane-old 2>&1 | grep -o 'database schema version[^"]*' | head -n 1
database schema version 128 is newer than this Arcane binary supports (target 126 for sqlite); downgrade requires ARCANE_ALLOW_DOWNGRADE=true and a database backup before startup
```

If `compose.yaml` stays at 3.2.0, the next `docker compose up -d` puts the 3.2.0 container back. The database, however, has already moved to the 3.2.1 format. The 3.2.0 manager judges that the database is newer and refuses to start. The container starts, but the manager's process exits right away. Whether it restarts repeatedly depends on Compose's `restart` setting (not tested).

The error asks you to take a backup and then pass `ARCANE_ALLOW_DOWNGRADE=true`. If you still want to go back to the old version, take a database backup and then pass this environment variable (not tested). Normally, you change `image` in `compose.yaml` to the new version.

```console
$ cd ~/arcane-old && sed -i 's#manager:v3.2.0#manager:v3.2.1#' compose.yaml && docker compose up -d
 Container arcane-old Recreate
 Container arcane-old Recreated
 Container arcane-old Starting
 Container arcane-old Started
$ arcane-cli -c ~/old.yml version | grep -E 'Server|Version'
  Version            3.2.1
  Arcane Server
  Version            v3.2.1

  Update available! New version: v3.3.0
```

## Upgrade agents too

Updating an agent works the same way, and you can start it from the manager. `system upgrade --agent <ID>` replaces that agent. With `--all`, all agents that have an update and the manager are replaced as one job. According to the source, the job replaces the agents first, in parallel, and replaces the manager afterward. Even if one agent fails, the updates of the other agents and the manager continue. You can see the progress with `--all --status`. None of this was tested.

Take a backup before you update the manager ([Backup destinations and the recovery key](../backups/README.md)).

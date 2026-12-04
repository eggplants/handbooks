# Backup: save the settings and data

On the morning the host's disk breaks, what you need is the settings as of yesterday. Re-entering employees, routes, and voice menus from scratch takes more than half a day. MikoPBX's state is concentrated in two places, `/cf` and `/storage`, so if you copy these two you can restore it.

## What to copy

| Directory | Contents | If you lose it |
|---|---|---|
| `/cf` | The settings database | You have to enter all the settings again |
| `/storage` | Recordings, call history, registered sound files, modules, logs | Past records and recordings are gone |

If you only want to protect the settings, it is enough to copy `/cf` and `media`, which holds the sound files, from `/storage`. `/cf` is under 1 MB, so copying it often is no burden.

## Stop it before copying

If you copy a database in the middle of a write, the copy can be corrupt. The reliable method is to stop the container before copying. If you use named volumes, bundle them into a `tar` with a disposable container that has the volumes attached.

```console
$ docker stop mikopbx
mikopbx
$ docker run --rm -v mikopbx_cf:/cf:ro -v mikopbx_storage:/storage:ro -v "$PWD/backup":/backup \
    debian:trixie-slim tar czf /backup/mikopbx-2026-12-03.tar.gz -C / cf storage
$ docker start mikopbx
mikopbx
$ du -h backup/mikopbx-2026-12-03.tar.gz
47M	backup/mikopbx-2026-12-03.tar.gz
```

If you assign host directories directly (the `compose.yaml` in [Installing MikoPBX](../intro/install.md)), stop the container and copy `/var/spool/mikopbx` with `tar` or `rsync`.

The phones cannot be used while the container is stopped, so do this at night. Copy to a different machine or external storage, not to the same disk.

## Restore

To restore, extract the contents into empty volumes and start the container with those volumes attached. Moving to another host follows the same steps.

```console
$ docker volume create mikopbx_cf
mikopbx_cf
$ docker volume create mikopbx_storage
mikopbx_storage
$ docker run --rm -v mikopbx_cf:/cf -v mikopbx_storage:/storage -v "$PWD/backup":/backup:ro \
    debian:trixie-slim tar xzf /backup/mikopbx-2026-12-03.tar.gz -C /
$ docker run -d -t --name mikopbx --hostname mikopbx --cap-add NET_ADMIN \
    -p 127.0.0.1:8080:80 -p 127.0.0.1:8443:443 \
    -v mikopbx_cf:/cf -v mikopbx_storage:/storage \
    ghcr.io/tkytel/mikopbx-docker:2026.9.5
```

When it has started, log in to the web interface and confirm that the list of employees and the call history are back. **A backup that you have not confirmed can be restored cannot be relied on.** After you take the first backup, try these steps once with volumes and a container under different names.

Use an image of the same version as when you took the backup, or a newer one. Opening data created with a newer version in an older image is not supported.

## What you do not need to copy

The container itself and the settings given through environment variables are not in the volumes. Keep `compose.yaml` together with the backup. Even if you specified ports or the time zone through environment variables, those values were written to the settings database at the first start, so they carry over when you restore `/cf`.

## Take backups regularly with a module

The marketplace has a module (Backup&Recovery module) for taking backups from the web interface and automatically on a schedule. According to the developers' documentation, using this module under Docker requires running the container with `--privileged`. If you do not want to widen privileges, it is easier to run the method above from the host's cron.

# PBX update: replace the image

New versions of MikoPBX do not come out at regular intervals. In 2026, the gap between versions was sometimes a few days and sometimes two months. New versions include not only added features but also security fixes, which matter for a PBX exposed to the Internet.

A MikoPBX installed on a physical or virtual machine fetches and installs a new version from "PBX update" in the web interface. Under Docker, this screen has no update button. It shows the following notice instead.

![The "PBX update" screen when running under Docker. It tells you to update by recreating the container](../images/screen-update.png)

As the notice says, you update by recreating the container.

## Update procedure

If you use Docker Compose, rewrite the tag in `image:` of `compose.yaml` to the new version and recreate the container.

```console
$ docker compose pull
$ docker compose up -d
```

For a container started with `docker run`, stop and delete it, then start it again with the same options and the new tag. Here is an example of upgrading from 2026.8.2 to 2026.9.5.

```console
$ docker exec mikopbx cat /etc/version
2026.8.2
$ docker stop mikopbx
mikopbx
$ docker rm mikopbx
mikopbx
$ docker run -d -t --name mikopbx --hostname mikopbx --cap-add NET_ADMIN \
    -p 127.0.0.1:8080:80 -p 127.0.0.1:8443:443 \
    -v mikopbx_cf:/cf -v mikopbx_storage:/storage \
    ghcr.io/tkytel/mikopbx-docker:2026.9.5
```

At startup, the new container examines the settings database in the volume and, if it is in the format of an older version, converts it to the new format. The lines that follow "Updating database structure..." in the startup log are that work. When startup finishes, you are on the new version.

```console
$ docker exec mikopbx cat /etc/version
2026.9.5
```

Employees created before the update are still there.

## What to do before updating

The database format is rewritten to match the new version. Even if you find a problem after updating, going back to the old image alone may not restore the earlier state. Before updating, take a backup of the two volumes ([Backup: save the settings and data](backup.md)).

If you use `latest` as the tag, you lose track of when and to which version you moved. Write the version in `compose.yaml`, such as `2026.9.5`, and upgrade when you decide to.

Modules are built for specific versions of MikoPBX. After you update the main system, open the modules screen and check whether any module has an update.

## Learn about new versions

New versions are published on the [releases page](https://github.com/mikopbx/Core/releases), and the changes are described there. Docker image tags are added after a release, so check the tags at the source of the image you use.

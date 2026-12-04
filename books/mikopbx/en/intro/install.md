# Installing MikoPBX

MikoPBX's Docker image provides everything from Asterisk to the web interface in a single container. This page first opens the web interface on your own PC, and then moves on to a configuration for connecting phones.

## Image

This book uses `ghcr.io/tkytel/mikopbx-docker`. [tkytel/mikopbx-docker](https://github.com/tkytel/mikopbx-docker) builds the MikoPBX source on Debian and publishes the result as this image. Its tags are the same as the MikoPBX versions.

The MikoPBX developers also publish images, as `mikopbx/mikopbx` (Docker Hub) and `ghcr.io/mikopbx/mikopbx`. Environment variables and volumes work the same way in every image, so the steps in this book work if you substitute the image name.

## Open the web interface locally

If you only want to see the web interface, publish just the web ports when you start the container.

```console
$ docker run -d -t --name mikopbx --hostname mikopbx --cap-add NET_ADMIN \
    -p 127.0.0.1:8080:80 -p 127.0.0.1:8443:443 \
    -v mikopbx_cf:/cf -v mikopbx_storage:/storage \
    ghcr.io/tkytel/mikopbx-docker:2026.9.5
a523cc5ee58625a462a946e5046ac1497e98e21987c23a1f29692557e869aabd
```

| Option | Meaning |
|---|---|
| `-d`, `-t` | Runs in the background and allocates a terminal. You can read the startup progress with `docker logs` |
| `--cap-add NET_ADMIN` | Grants permission to configure the network. This follows the `compose.yaml` that comes with the image |
| `-p` | Opens the container's ports 80 and 443 on the host's ports 8080 and 8443. Because of the `127.0.0.1:` prefix, other machines cannot reach them |
| `-v` | Puts `/cf`, where the settings live, and `/storage`, where recordings and logs live, on volumes |

Startup takes about 40 seconds. When the following lines appear at the end of `docker logs`, startup has finished.

```console
$ docker logs mikopbx | tail -17
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
|               All services are fully loaded welcome                |
|                          MikoPBX 2026.9.5                          |
|            built on 2026-11-21 01:08:07 (x64) in Docker            |
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
|                        Web Interface Access                        |
|                                                                    |
| Local Network Address:                                             |
| https://172.17.0.6                                                 |
|                                                                    |
| Web credentials:                                                   |
|    Login: admin                                                    |
|    Password: admin                                                 |
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
| SSH access disabled!                                               |
|                                                                    |
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
```

The address shown is the one seen from inside the container. In the browser on the host, open the published port at `http://127.0.0.1:8080`. The login name and the password are both `admin`, and you are asked to change them after the first login ([Log in to the web interface](../basics/login.md)).

Started this way, the container does not publish the SIP and RTP ports, so phones outside the host cannot connect. To connect phones, use the following configuration.

## Two volumes

The data that MikoPBX writes is split between two directories.

![After the container is recreated, /cf (settings) and /storage (recordings and logs) are still there](../images/docker-volumes.svg)

| Directory | What it holds |
|---|---|
| `/cf` | The settings database (`/cf/conf/mikopbx.db`) |
| `/storage` | Call recordings, the call history database, logs, music on hold, and modules |

Even if you delete the container, you can restore the original state by starting it again with the same volumes, as long as these two directories survive. Updating MikoPBX relies on the same property: you recreate the container from the new image ([PBX update: replace the image](../maintenance/update.md)).

## Connect to the host network with Docker Compose

When you run MikoPBX with phones connected, attach the container directly to the host's network. You no longer have to publish the SIP and RTP ports one by one, and MikoPBX sees the source IP addresses as they are.

Keep the data in directories on the host, and create a low-privilege user to own them. The purpose is to make the ID of the user `www`, which runs the web interface inside the container, match this user.

```console
$ sudo adduser --disabled-password --gecos "" www-user
$ sudo mkdir -p /var/spool/mikopbx/cf /var/spool/mikopbx/storage
$ sudo chown -R www-user:www-user /var/spool/mikopbx
```

Write `compose.yaml` as follows.

```yaml
# compose.yaml
services:
  mikopbx:
    image: ghcr.io/tkytel/mikopbx-docker:2026.9.5
    container_name: mikopbx
    hostname: mikopbx
    network_mode: host
    cap_add:
      - NET_ADMIN
    tty: true
    restart: unless-stopped
    volumes:
      - /var/spool/mikopbx/cf:/cf
      - /var/spool/mikopbx/storage:/storage
    environment:
      - ID_WWW_USER=${ID_WWW_USER}
      - ID_WWW_GROUP=${ID_WWW_GROUP}
      - PBX_NAME=acme-pbx
      - PBX_TIMEZONE=Asia/Tokyo
      - SSH_PORT=2222
```

At startup, pass the IDs of the user you just created in `ID_WWW_USER` and `ID_WWW_GROUP`.

```console
$ ID_WWW_USER="$(id -u www-user)" ID_WWW_GROUP="$(id -g www-user)" docker compose up -d
 Container mikopbx Creating 
 Container mikopbx Created 
 Container mikopbx Starting 
 Container mikopbx Started 
```

The startup log shows that the ID of `www` inside the container was rewritten to the ID of the host user.

```console
$ docker compose logs | grep 'Updated user ID'
mikopbx  |    Updated user ID: 20778 → 1000
```

Because the container is on the host's network, the web interface opens on the host's ports 80 and 443. If another web server runs on the host, change the ports ([Start MikoPBX with different ports](../recipes/ports.md)).

**An environment variable that changes a port or the time zone is only written to the settings on the first start, and takes effect from the next start.** Right after you start with the `compose.yaml` above, the SSH port is still 22 and the time is shown in the default time zone. After one restart with `docker compose restart`, the SSH port becomes 2222 and the time changes to Japan time. The environment variables are listed in [Environment variables](../appendix/env.md).

## Other ways to install

MikoPBX is also distributed in forms other than Docker. This book does not cover them, so here are links to the official documentation.

| Method | Description |
|---|---|
| ISO image | Install on a physical machine or a virtual machine (VMware, VirtualBox, Hyper-V, Proxmox, and others). Download it from the [releases page](https://github.com/mikopbx/Core/releases) |
| LXC | Run as a Proxmox container |
| Cloud | Start from an image for AWS, Google Cloud, Microsoft Azure, and others |

The procedures are under "Installation" at <https://docs.mikopbx.com/mikopbx/english/>.

# Restart and shutdown

The settings were saved but do not take effect, or something behaves oddly. A restart is the first thing that comes to mind, but restarting a PBX drops all calls in progress. Before you press the button, you should check that nobody is on a call.

## Restart from the web interface

Open "Restart" in the menu and a list of calls in progress and two buttons appear. If there are no calls, "There are no active calls at the moment" is shown.

![The "Restart" screen. Two buttons are at the top and the calls in progress are shown below](../images/screen-restart.png)

| Button | Behavior |
|---|---|
| Restart MikoPBX | Restarts the whole of MikoPBX |
| Shutdown MikoPBX | Stops MikoPBX |

**Under Docker, pressing either button ends the container.** This is because restarting MikoPBX means ending everything inside the container. What happens afterward is decided by the container's restart policy.

| Restart policy | After you press "Restart MikoPBX" |
|---|---|
| None (the default of `docker run`) | The container stays stopped. Start it with `docker start mikopbx` |
| `restart: unless-stopped` or `always` | Docker starts the container again. The result is a restart |

The `compose.yaml` in [Installing MikoPBX](../intro/install.md) specifies `restart: unless-stopped`, so you can restart with the button. "Shutdown MikoPBX" is also, from Docker's point of view, the end of the container, so Docker starts a container with this policy again. If you want it to stay stopped, use `docker compose stop` below. If you press this button on a container with no restart policy, the whole web interface stops too, and the phones are unusable until you log in to the host and start it again.

## Restart from the command line

If you run under Docker, operating with Docker commands is the reliable way.

```console
$ docker restart mikopbx
mikopbx
```

With Docker Compose, use `docker compose restart`; to stop, use `docker compose stop`; and to start, use `docker compose start`. Startup takes about 40 seconds, during which the phones cannot be used.

## Restart only Asterisk

When you only want to redo call processing, you can restart just Asterisk.

```console
$ docker exec mikopbx asterisk -rx 'core restart now'
```

Asterisk comes back in a dozen or so seconds, and the phones reconnect at their next registration renewal. In this case too, calls in progress are dropped. If you want to wait for calls to finish before restarting, use `core restart gracefully` instead of `core restart now`.

## Nightly restart

If you turn on "Restart PBX every night" in "General settings", MikoPBX restarts automatically at night. It is provided as a remedy for environments that become unstable after running for a long time. Under Docker, use it only with a container that has a restart policy.

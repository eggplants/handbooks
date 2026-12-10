# Detect image updates and apply them

You run `acme/web:1` from an internal registry as a container named `web`. Until now you checked with `docker pull` whether a new image had been pushed. Arcane checks the registry periodically and lists the updates. You can apply them by hand, or leave that to a fixed schedule.

## Check whether an update exists

For the tag of the image that a container uses, Arcane looks up the latest digest in the registry and compares it with the digest of the image on the host. If they differ, there is an update. How often it checks is set by "Image Update Watcher" under "Automations" in Settings. It is enabled by default and checks at minute 0 of every hour (`0 * * * *`).

![Compare the digest of the image on the host with the digest of the image in the registry. If they differ, there is an update. After a docker pull on the host, it shows no update](../images/updates-detect.svg)

![Automations in Settings. Image Update Watcher is enabled and Auto Update is disabled](../images/screen-settings-updates.png)

To check by hand, use "Check Updates" on the Updates screen or `arcane-cli images updates check` in the CLI. For the registry, Arcane uses the credentials you registered in [Store credentials for a private registry](../images/README.md#store-credentials-for-a-private-registry).

```console
$ arcane-cli images updates check localhost:5000/acme/web:1 --agent 0

  Image Update Status
  Image              localhost:5000/acme/web:1
  Has Update         false
  Check Time         2026-12-09 23:48:42.80908156 +0000 UTC
  Response Time      15ms
$ arcane-cli images updates check localhost:5000/acme/web:1 --agent 0

  Image Update Status
  Image              localhost:5000/acme/web:1
  Has Update         true
  Update Type        digest
  Current Version    1
  Latest Version     sha256:46a74cca907e
  Check Time         2026-12-09 23:48:43.305693492 +0000 UTC
  Response Time      15ms
```

Before the second run, a new image was pushed to the same tag, `1`. The tag did not change, but the digest did, so it reports an update. `digest` in `Update Type` indicates, as here, that the content under the same tag was replaced.

On screen, Updates lists the containers that have updates.

![The Updates screen. The web container shows its current and latest digest](../images/screen-updates.png)

Even when the running container is old, if the host has already pulled that tag with `docker pull`, it reports no update. When tried in this state, the container still used the old image, but `Has Update` was `false` and it was not listed in Updates either. This is because Arcane compares the image that the host has under that tag with the registry. Apply updates with Arcane's operations, not with `docker pull` on the host. With Arcane's operation, pulling the image and recreating the container happen in one step.

## Apply an update by hand

On the Updates screen, press "Update" on a container's row, or press "Update All" at the upper right. In the CLI, use `arcane-cli containers update`.

```console
$ curl -s localhost:8400 | head -n 1
<!DOCTYPE html>
$ arcane-cli containers update web --agent 0

  ✓ Container web updated successfully
$ curl -s localhost:8400
v2
$ docker ps --format '{{.Names}} {{.Ports}}' --filter name='^web$'
web 0.0.0.0:8400->80/tcp, [::]:8400->80/tcp
```

Before the update, the page was HTML (the first line is `<!DOCTYPE html>`), and after the update it changed to `v2` from the new image. The container was recreated, but the port stayed the same. Whether the updates of Compose projects appear in the "Projects" tab of Updates was not tested.

## Apply updates automatically at fixed times

If you enable "Auto Update" under "Automations" in Settings, Arcane updates containers that have updates on a fixed schedule. It is disabled by default, and the schedule is every day at 0:00 (`0 0 * * *`). "Image Update Watcher" checks whether an update exists, so enable that as well.

A per-container switch decides which containers are subject to automatic updates. It is the "Auto-Update" switch in the container's "Overview", and it is enabled by default. In the CLI, switch it with `arcane-cli containers auto-update`.

The schedule was changed to every minute, and whether an update happened was compared between a container with the switch off and one with it on. A new image was pushed so that the update was detected, and then about a minute passed.

```console
$ arcane-cli settings set autoUpdateInterval '* * * * *' --agent 0

  ✓ Settings updated successfully
$ arcane-cli settings set autoUpdate true --agent 0

  ✓ Settings updated successfully
$ arcane-cli containers auto-update web --enabled=false --agent 0

  ✓ Auto-update disabled for container web
$ curl -s localhost:8400
v2
```

The container with the switch off was not updated after about a minute. When the switch was turned on, it was updated in the next run.

```console
$ arcane-cli containers auto-update web --enabled=true --agent 0

  ✓ Auto-update enabled for container web
$ curl -s localhost:8400
v3
$ arcane-cli updater history --agent 0 -n 3

┌──────────┬───────────┬─────────┬─────────┬──────────────────┐
│ RESOURCE │ TYPE      │ STATUS  │ APPLIED │ STARTED          │
├──────────┼───────────┼─────────┼─────────┼──────────────────┤
│ web      │ container │ updated │ true    │ 2026-12-09 23:50 │
└──────────┴───────────┴─────────┴─────────┴──────────────────┘

Total: 1 history entries
```

The "updated" row in the history is the run that updated the container after the switch was turned on. Whether the runs while the switch was off are kept in the history was not checked. The Event Log also records "Auto-update: container web".

### `arcane-cli updater run`: a manual run ignores the switch

`arcane-cli updater run` runs an update right now. This manual run does not look at the per-container switch. It updates a container whose switch is off too.

```console
$ arcane-cli containers auto-update web --enabled=false --agent 0

  ✓ Auto-update disabled for container web
$ arcane-cli updater run --agent 0

  Updater Results
  Checked            1
  Updated            1
  Skipped            0
  Failed             0
  Duration           444.852632ms
$ curl -s localhost:8400
v4
```

`Updated 1` appeared, and the container whose switch had been turned off was updated to `v4`. The only thing confirmed is that `updater run` updated a container whose switch was off. How the label or the `autoUpdateExcludedContainers` setting works, and how "Update All" on Updates behaves when it runs outside the schedule, were not tested.

## Exclude a container from automatic updates

Besides the container's switch, you can exclude a container with a label. A container with the label `com.getarcaneapp.arcane.updater=false` is not subject to automatic updates. You cannot change a container whose behavior is set by the label with the switch on screen or in the CLI. What the example confirmed is only the response that the switch cannot change it. It did not confirm that the update is skipped.

```console
$ docker run -d --name web2 --label com.getarcaneapp.arcane.updater=false -p 8401:80 localhost:5000/acme/web:1
cf9f060f534b03bf2ce5501d07167c73680cf3b0bbc9464141c0dab68afab078
$ arcane-cli containers auto-update web2 --enabled=true --agent 0 2>&1 | grep -o 'Automatic updates for this container[^"]*'
Automatic updates for this container are set by its com.getarcaneapp.arcane.updater label. Change the label to change this setting.
```

In a Compose project, write the same label in the service's `labels`.

You can also decide which containers are subject to automatic updates with `autoUpdateMode` (default: `exclude`) and `autoUpdateExcludedContainers` in Settings. The meaning of these two values was not tested.

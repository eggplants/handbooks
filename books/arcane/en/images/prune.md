# Remove unused items

The host's `/var/lib/docker` is larger than you expected. Most of the growth comes from unused images left behind each time you recreate a project. Arcane calls this cleanup "prune". There are two entry points on screen where you decide what to delete and how far to go, plus the scheduled prune in Settings.

## Remove images only

On the Images screen, choose "Prune Unused" from "Actions" at the upper right, and a dialog opens that targets images only.

![The Prune Unused Images dialog. Choose from three ranges: Dangling Only, All Unused, and Older Than](../images/screen-prune-images.png)

There are three ranges, and the default is "Dangling Only". Whichever you choose, images referenced by containers are not deleted. As the dialog's description says, this operation runs on all registered agents.

| Range | What it deletes |
|---|---|
| Dangling Only | Images without a tag (`<none>`) |
| All Unused | All images not referenced by any container |
| Older Than | Images older than the period you specify |

The CLI's `arcane-cli images prune` limits itself to untagged images only when you add `--dangling`. Without it, the command deletes all unused images. This is the opposite of the dialog's default, so be careful.

```console
$ arcane-cli images list --agent 0 --json | jq -r '.data[] | select(.inUse | not) | [.repo, .tag] | @tsv'
<none>	<none>
alpine	3.20
busybox	1.36
ghcr.io/getarcaneapp/tools	latest
postgres	19-alpine
$ arcane-cli images prune --dangling --agent 0 --yes

  ✓ Pruned 4 images, reclaimed 12.2 KiB
$ arcane-cli images prune --agent 0 --yes

  ✓ Pruned 13 images, reclaimed 651.7 MiB
$ arcane-cli images list --agent 0 --json | jq -r '.data[] | [.repo, .tag, .inUse] | @tsv'
ghcr.io/getarcaneapp/manager	v3.2.1	true
gitea/gitea	1-rootless	true
nginx	alpine	true
python	3-alpine	true
redis	alpine	true
registry	2	true
zenko/cloudserver	latest	true
```

The `<none>` at the top of the list is the untagged image. With `--dangling`, only that one was deleted. Without `--dangling`, the four unused images (`alpine:3.20`, `busybox:1.36`, `tools:latest`, and `postgres:19-alpine`) were deleted, and only the images in use remained. The numbers in "Pruned 4 images" and "Pruned 13 images" are not the number of images deleted. The CLI prints, as it is, the number of deletion records that Docker returns (confirmed in the source). The records include separate entries for removing a tag and for deleting an image or a layer, so the count is larger than the number of images.

## Prune the whole system at once

Besides images, you sometimes want to delete stopped containers, unused networks, volumes, and the build cache in one go. The "Prune" button on the dashboard is the entry point for that.

![The Confirm System Prune dialog. Choose a range for each of containers, images, networks, volumes, and the build cache](../images/screen-prune-system.png)

Choose the range to delete for each item.

| Item | Available ranges | Default |
|---|---|---|
| Containers | None, Stopped Containers, Older Than | Stopped Containers |
| Images | None, Dangling Only, All Unused, Older Than | Dangling Only |
| Networks | None, Unused Networks, Older Than | Unused Networks |
| Volumes | None, Anonymous Only, All Unused | None |
| Build Cache | None, Unused Only, All Cache, Older Than | None |

If you run it with the defaults, all stopped containers are deleted. A container that you have stopped only temporarily is no exception. Volumes are not deleted by default. They hold data, so choose "All Unused" only after you check what is in them. The "Agent" field at the top of the dialog lets you choose the host to run on.

The CLI's `arcane-cli system prune` has no flag for choosing a range. It deletes stopped containers, untagged images, and unused networks, and it does not touch volumes or the build cache (confirmed in the source).

```console
$ arcane-cli system prune --agent 0 --yes

  System Prune Results
  Space Reclaimed    0 B
$ docker ps -a --format '{{.Names}}' | grep stopped-one; docker network ls --format '{{.Name}}' | grep idle; docker volume ls --format '{{.Name}}' | grep idle
idle-vol
```

The stopped container `stopped-one` and the unused network `idle-net` were deleted. Only the volume `idle-vol` remains. `Space Reclaimed` is 0 B, yet the container and the network are gone. This number is not a guide to whether anything was deleted.

## Prune on a schedule

You can also run prune without pressing it by hand. This feature was not tested. If you enable "Scheduled Prune" under "Automations" in Settings, Arcane deletes unused containers, images, volumes, networks, and build cache on a fixed schedule, with a range for each item. It is disabled by default, and the schedule is every day at 0:00 (`0 0 * * *`).

![Automations in Settings. The Scheduled Prune switch is off by default](../images/screen-settings-automations.png)

The range to delete is set by `pruneContainerMode`, `pruneImageMode`, `pruneVolumeMode`, `pruneNetworkMode`, and `pruneBuildCacheMode` in Settings. The values correspond to the ranges in the dialog. The default for volumes and the build cache should be None, as in the dialog. When you widen the range for volumes, check what `pruneVolumeMode` is set to before you enable the schedule.

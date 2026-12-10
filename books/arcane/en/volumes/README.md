# Inspect and protect volume contents

The named volume `appdata` holds an application's data. You want to check what is in the files. On the host, the volume's actual data is at `/var/lib/docker/volumes/appdata/_data`, but you are reluctant to open Docker's data area directly. You could get into a container to check, but the container is not necessarily running. Arcane's Volumes screen has everything you need: viewing the inside of a volume, rewriting it, backing it up, and restoring it.

## The volume list and detail screen

Open Volumes in the sidebar, and the volumes of all hosts are in one table. As in the container list, it has an "Agent" column, "Status" (whether the volume is in use), the size, and the creation time. If volumes with the same name exist on two hosts, like `notes_notes_data`, there are two rows.

![The Volumes list. It has an Agent column, and the volumes of docker01 and docker02 are listed](../images/screen-volumes-list.png)

Click a name to go to the detail screen. It has three tabs: "Overview", "Workspace", and "Backups". "Overview" shows the driver, the scope, the creation time, the mount point on the host, and the containers that use the volume.

## Workspace: view and rewrite the files inside

The "Workspace" tab shows the files in the volume as a tree. Select a file and it opens in the editor. The buttons at the upper right let you create files and folders and upload files.

![The workspace of appdata. A logs folder and hello.txt appear in the tree](../images/screen-volume-workspace.png)

The CLI has the same operations.

```console
$ arcane-cli volumes workspace appdata

┌───────────┬──────┬──────┬──────────────────────┐
│ PATH      │ TYPE │ SIZE │ MODIFIED             │
├───────────┼──────┼──────┼──────────────────────┤
│ logs      │ dir  │      │ 2026-12-09T23:47:46Z │
│ hello.txt │ file │ 19 B │ 2026-12-09T23:47:46Z │
└───────────┴──────┴──────┴──────────────────────┘
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes workspace cat appdata hello.txt
hello from appdata
Selected volume: appdata — docker01 (0)
$ echo 'new file' > note.txt
$ arcane-cli volumes workspace put appdata note.txt notes/note.txt --yes

  ✓ File notes/note.txt written to volume appdata
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes workspace appdata notes

┌────────────────┬──────┬──────┬──────────────────────┐
│ PATH           │ TYPE │ SIZE │ MODIFIED             │
├────────────────┼──────┼──────┼──────────────────────┤
│ notes/note.txt │ file │ 9 B  │ 2026-12-09T23:47:47Z │
└────────────────┴──────┴──────┴──────────────────────┘
Selected volume: appdata — docker01 (0)
```

`put` asks for confirmation, so `--yes` skips it. The `workspace` subcommands (`cat`, `put`) go before the volume name. The number of files shown at once is set by `volumeWorkspaceMaxEntries` in Settings (default: 10000), and the size of a file the editor can open is set by `volumeWorkspaceMaxFileSizeMb` (default: 10 MB). The default values were confirmed in the source.

### A helper container for viewing stays behind

To look inside a volume, Arcane runs a helper container from the image `ghcr.io/getarcaneapp/tools` with the volume mounted. Its name is random, like `frosty_hypatia`.

```console
$ docker ps --filter ancestor=ghcr.io/getarcaneapp/tools --format '{{.Names}}\t{{.Status}}'
frosty_hypatia	Up Less than a second
$ docker volume rm appdata
Error response from daemon: remove appdata: volume is in use - [88ee3055b209d9df66819ccb4bee98791882cfc094814a7d05a2b78822cea4fc]
```

The container does not disappear right after the operation ends. It appears under "Containers Using This Volume" on the detail screen. For that reason, running `docker volume rm` on the host is refused with "volume is in use". Ten minutes after its last use (the `volumeHelperIdleTimeout` setting), a cleanup that runs every five minutes removes the helper (both confirmed in the source). If you cannot wait, let Arcane delete it. `arcane-cli volumes delete` clears the helper first and then deletes the volume.

## Rename a volume

Docker has no operation for renaming a volume. Arcane's `volumes rename` moves the contents to a volume with the new name.

```console
$ docker run --rm -v tmpvol:/data alpine:3.20 sh -c 'echo keep > /data/f.txt'
$ arcane-cli volumes rename tmpvol tmpvol2 --yes

  ✓ Volume tmpvol renamed to tmpvol2
Selected volume: tmpvol — docker01 (0)
$ arcane-cli volumes workspace cat tmpvol2 f.txt
keep
Selected volume: tmpvol2 — docker01 (0)
$ docker volume ls --format '{{.Name}}' | grep tmpvol
tmpvol2
```

The contents moved to `tmpvol2` as they were, and `tmpvol` is gone. You can rename only a volume that no container uses. If a container uses it, the rename was refused with a 409, "source volume is still attached to 1 container(s)". Arcane stops the helper for viewing first. If a project's `compose.yaml` points to the old name, fix `compose.yaml` after the rename.

## Back up and restore

Press "Create Backup" in the "Backups" tab, or run `volumes backups create` in the CLI. The backup proceeds asynchronously, and its status changes from "running" to "succeeded".

```console
$ arcane-cli volumes backups create appdata

  ✓ Backup started for volume appdata
  ID                 appdata-1796860068321847111-e2e9d2be
  Status             running
  Destination        local
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes backups list appdata

┌──────────────────────────────────────┬──────┬───────────────────────────────┬───────────┬─────────┬─────────────┬────────┐
│ ID                                   │ SIZE │ CREATED                       │ STATUS    │ TRIGGER │ DESTINATION │ FORMAT │
├──────────────────────────────────────┼──────┼───────────────────────────────┼───────────┼─────────┼─────────────┼────────┤
│ appdata-1796860068321847111-e2e9d2be │ 34 B │ 2026-12-09T23:47:48.32184968Z │ succeeded │ manual  │ local       │ rustic │
└──────────────────────────────────────┴──────┴───────────────────────────────┴───────────┴─────────┴─────────────┴────────┘
Selected volume: appdata — docker01 (0)

  No volume is mounted at /backups in the Arcane container. Backups will only live inside Docker unless you mount a host path.
$ arcane-cli volumes backups files $(arcane-cli volumes backups list appdata --json | jq -r '.data[0].id')
hello.txt
logs
logs/app.log
notes
notes/note.txt
Selected volume: appdata — docker01 (0)
Selected backup: appdata (appdata-1796860068321847111-e2e9d2be) — docker01 (0)
```

`backups files` prints the list of files inside a backup. The backup format is `rustic`, which makes encrypted snapshots. For the destination, `local` is `/backups` in Arcane's container, and an S3-compatible bucket can also be chosen. Here, no host directory is mounted at `/backups`. That is why the "Backups" tab shows a warning.

![The Backups tab of appdata. A recovery key warning and a mount warning appear](../images/screen-volume-backups.png)

As the warning says, a backup without a mount exists only inside a Docker volume (`arcane-backups`) and does not appear in a host directory. [Backup destinations and the recovery key](../backups/README.md) explains how to prepare a destination, the recovery key, and the setting that takes backups automatically at fixed times.

Break the volume, and restore it.

```console
$ docker run --rm -v appdata:/data alpine:3.20 sh -c 'rm -rf /data/logs; echo broken > /data/hello.txt'
$ arcane-cli volumes workspace cat appdata hello.txt
broken
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes backups restore appdata $(arcane-cli volumes backups list appdata --json | jq -r '.data[] | select(.trigger == "manual") | .id') --yes

  ✓ Restore of volume appdata from backup appdata-1796860068321847111-e2e9d2be initiated
Selected volume: appdata — docker01 (0)
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes workspace cat appdata hello.txt
hello from appdata
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes workspace appdata

┌───────────┬──────┬──────┬──────────────────────┐
│ PATH      │ TYPE │ SIZE │ MODIFIED             │
├───────────┼──────┼──────┼──────────────────────┤
│ logs      │ dir  │      │ 2026-12-09T23:47:46Z │
│ notes     │ dir  │      │ 2026-12-09T23:47:47Z │
│ hello.txt │ file │ 19 B │ 2026-12-09T23:47:46Z │
└───────────┴──────┴──────┴──────────────────────┘
Selected volume: appdata — docker01 (0)
```

`hello.txt` and `logs` both went back to their state at the time of the backup. Before a restore, Arcane automatically backs up the current state. In the "Trigger" column of the list, a backup taken by hand is "Manual" (`manual` in the CLI), and one taken automatically before a restore is "Pre-restore safety" (`safety`).

```console
$ arcane-cli volumes backups list appdata --json | jq -r '.data[] | [.trigger, .size] | @tsv'
safety	16
manual	34
Selected volume: appdata — docker01 (0)
```

If you restore by mistake, you should be able to go back with the `safety` backup taken just before. Restoring from it was not tested.

### Restore only some of the files

With `--path`, only the specified path is restored.

```console
$ docker run --rm -v appdata:/data alpine:3.20 sh -c 'rm -rf /data/logs; echo broken > /data/hello.txt'
$ arcane-cli volumes backups restore appdata $(arcane-cli volumes backups list appdata --json | jq -r '.data[] | select(.trigger == "manual") | .id') --path hello.txt --yes

  ✓ Restore of 1 path(s) into volume appdata initiated
Selected volume: appdata — docker01 (0)
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes workspace cat appdata hello.txt
hello from appdata
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes workspace appdata

┌───────────┬──────┬──────┬──────────────────────┐
│ PATH      │ TYPE │ SIZE │ MODIFIED             │
├───────────┼──────┼──────┼──────────────────────┤
│ notes     │ dir  │      │ 2026-12-09T23:47:47Z │
│ hello.txt │ file │ 19 B │ 2026-12-09T23:47:46Z │
└───────────┴──────┴──────┴──────────────────────┘
Selected volume: appdata — docker01 (0)
```

Only `hello.txt` was restored, and the `logs` that was deleted stays deleted.

### Containers during a restore

If a container uses the volume, Arcane stops it before the restore and starts it again afterward. The container's `StartedAt` was different before and after the restore. The processes inside the container stop once.

```console
$ docker run -d --name usevol -v appdata:/data alpine:3.20 sleep 600
99ad35fe13c380e2f3e5fbcfb6d66b3380d40d2c09e9892a2c43c25559191af9
$ docker inspect usevol --format '{{.State.StartedAt}}'
2026-12-09T23:48:14.046080541Z
$ arcane-cli volumes backups restore appdata $(arcane-cli volumes backups list appdata --json | jq -r '.data[] | select(.trigger == "manual") | .id') --yes

  ✓ Restore of volume appdata from backup appdata-1796860068321847111-e2e9d2be initiated
Selected volume: appdata — docker01 (0)
Selected volume: appdata — docker01 (0)
$ docker inspect usevol --format '{{.State.Status}} {{.State.StartedAt}}'
running 2026-12-09T23:48:26.922487723Z
```

## Remove unused volumes

`volumes prune` deletes anonymous volumes that no container uses. In the source, `all` is not passed to Docker's prune, so named volumes are not affected. This was not tested. Volumes hold data, and what is deleted does not come back. Before you delete, check the names with `volumes list`. The following list shows at most the 20 items that the CLI returns at one time. What appears here are anonymous volumes whose names are 64-digit hexadecimal strings, and it does not include named volumes such as `appdata`. The `true` at the right end marks a volume used by a container.

```console
$ arcane-cli volumes list --agent 0 --json | jq -r '.data[] | [.name, .inUse] | @tsv'
02719c018f8b91c53d054fe3f907105175a8e613d479e9981abe39eead7c1137	false
02d36cd82c88eda95d24008448a2385b9dedcd21ab9090bdc6a1354f81373524	false
034fcbe039fd0435acda0c40de1de86dd2ebcae457b0ac37ae64b613d9ef92ab	false
087375dadeb6cdc85519ac259c31a3e540bc679ad5dbba58e70bf2dc34b3bef8	false
0883e0cbca7b46e49eee006835da359d36b295b59e2c5f7c580c931e4c2144ae	false
0946c8e98d36ed1fe4fea9e84f4fdc40833a1a6cd29d837d1261acc8c82c639e	false
0b6592eecb57d41b1d61b4af65e28011516f22b294df25a6d0353785a39ae89d	false
0c46b81e2cd7fdd878a6dfe7b0150adf80ca57a7b19f1cd6fdb0b472771dc912	false
0ef0585dcb98eef77f4705e748da275da600376dfd6296aa7e5d7a3271959346	false
12f0bb468e15e125af18f255b0c2b22ea6e01abbb1198ca54fb2ccb50bc054c3	true
18c75712e350bd9f8dcc9bbf89e978d78cd0ccf48fcc17df283914f26d63ac15	false
1aeeaae33ed97e8b286641990dd8eb198fc640f216b0279250474cf54fc4edf2	false
20c6d04025fad0eba94928cf3e89cd863ecf0e212f4a08e02a08598595058b3a	false
264ac3c22e4a89f54508329076f5426887b72f14228c70bdade5fcb938bcecaf	false
28a38b1d3695fe57b687919f2d8b75223a37b26098148a76a47f6a34248f2d6e	false
29a9051919f875116e269cdb645be0980b5d127ce0a9184b609a30b68a6e9d5b	false
2a0dac3a7624e3c333dc96d010fbf17492d136e76978db8526b7a802cd3be581	false
2af39990839841e47b38752a4c7466cf61a154220f65b4eeadc5cd0db69ac91a	false
2ba2e0c0efdc4b014e545cbeac42e13aa90723068520f54c5d3786e6f4b6984b	false
2ebd93dc80f11df622b6240a966c821227097ac69f96ce3215b70f4d9eeb1065	false
```

`volumes prune` clears the helper containers first and then looks for unused volumes (confirmed in the source). It is not run here.

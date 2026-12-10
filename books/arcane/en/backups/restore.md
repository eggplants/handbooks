# Restore projects and Arcane itself

Suppose you accidentally overwrote the volume that holds the page data of a project called `wiki`. If it is only one volume, you can restore it with the method in [Inspect and protect volume contents](../volumes/README.md). When you want to restore a project's `compose.yaml` and the contents of its volumes to the same point in time, use a project backup.

## Back up a project

In the "Backups" tab of the project's details, press "Back up now". In the dialog, you decide whether to include the volume data, whether to stop the containers during the backup, and where to store it.

![The project backup dialog. Choose the volumes to include, stopping containers, and the destination](../images/screen-project-backup-dialog.png)

"Stop containers during backup" is on by default. Only the running containers of this project are stopped while the backup runs, and they are started again when it finishes. The stopped containers of this project and the containers of other projects stay as they are.

The backup contains the project's files (`compose.yaml` and `.env`) and the data of the volumes you chose. When the backup is done, it appears in the list.

![The project's Backups tab. The backup that was taken appears in the list](../images/screen-project-backups.png)

## Restore a project

Overwrite the volume data, then restore.

```console
$ curl -s localhost:8300
welcome to the wiki
$ docker exec wiki-web-1 sh -c 'echo changed > /usr/share/nginx/html/index.html; rm /usr/share/nginx/html/two.html'
$ curl -s localhost:8300
changed
$ curl -s -o /dev/null -w '%{http_code}\n' localhost:8300/two.html
404
```

From the menu of a row in the list, choose "Restore". In the dialog, choose what to restore (the project files, the volumes) and whether to redeploy after restoring.

![The project restore dialog. The project files and the wiki_data volume are selected](../images/screen-project-restore.png)

Before restoring, Arcane backs up the current state as a safeguard. If the restore fails, that backup brings the project back (confirmed in the source). In this example, the API that the screen's operation calls was called from a script. Restoring by pressing the button on screen gave the same result.

```console
$ curl -s localhost:8300
welcome to the wiki
$ curl -s -o /dev/null -w '%{http_code}\n' localhost:8300/two.html
200
$ docker ps --format '{{.Names}} {{.Status}}' --filter name=wiki
wiki-web-1 Up 17 seconds
```

The `index.html` that was overwritten came back, and the deleted `two.html` came back too. The container was stopped and started again, so its "Up" time is short. The row's menu also has "Restore as new project". It creates a project with a different name from the backup. This was not tested.

The CLI has no command for project backups. Use the screen or the API.

## Back up and restore Arcane itself

Arcane's own data (users, settings, destinations, secret values, and so on) is protected by a system backup. A recovery key is required to take one ([Backup destinations and the recovery key](README.md)). Here, a variable `MARK` is created in Arcane as a marker before the backup is taken. The key has been copied to `~/recovery-key`.

```console
$ arcane-cli admin backups recovery generate --save --agent 0 | tee ~/recovery-out

  Generated Recovery Key
RO4PSA-C5IDD4-HT47EX-APC7JF-5K2OTU-F63W3D-YZ5RLJ-7AUGT6

  ✓ Recovery key stored on the server

  Store this recovery key somewhere safe. Backups encrypted with it cannot be restored without it.
$ arcane-cli variables create --key MARK --value before

  ✓ Variable MARK created successfully
  ID                 fac19082-8cc9-406b-81d6-eb3721292a80
  Key                MARK
  Secret             false
  Inject             false
  Scope              all agents
$ arcane-cli admin backups create --agent 0

  ✓ Backup system-5410aef4-4a66-488d-b994-0cc2d1eb64b1 created successfully
  ID                 system-5410aef4-4a66-488d-b994-0cc2d1eb64b1
  Status             running
  Destination        local
$ arcane-cli admin backups list --agent 0

┌─────────────────────────────────────────────┬───────────┬─────────┬─────────────┬─────────┬────────────────┬──────────────────┐
│ ID                                          │ STATUS    │ TRIGGER │ DESTINATION │ SIZE    │ S3 DESTINATION │ CREATED          │
├─────────────────────────────────────────────┼───────────┼─────────┼─────────────┼─────────┼────────────────┼──────────────────┤
│ system-5410aef4-4a66-488d-b994-0cc2d1eb64b1 │ succeeded │ manual  │ local       │ 6.1 MiB │                │ 2026-12-10 00:21 │
└─────────────────────────────────────────────┴───────────┴─────────┴─────────────┴─────────┴────────────────┴──────────────────┘
```

When you take a system backup on the manager, a backup with the same ID is taken at the same time on the connected remote agents. In the screen's list, docker02's row appears with the trigger "Manager". The CLI example drops the `manager` rows from the list and looks only at docker01's backup.

![The list of system backups. The row with the same ID as docker01's manual backup appears on docker02 with the trigger "Manager"](../images/screen-backups-list.png)

After the backup was taken, the variable `MARK` was deleted and another variable, `OTHER`, was added.

```console
$ arcane-cli variables delete $(arcane-cli variables list --json | jq -r '.[0].id') --yes

  ✓ Variable deleted successfully
$ arcane-cli variables create --key OTHER --value after

  ✓ Variable OTHER created successfully
  ID                 32459dcb-6cd4-48d7-8c45-514817fc6ce5
  Key                OTHER
  Secret             false
  Inject             false
  Scope              all agents
$ arcane-cli variables list --json | jq -r '.[].key'
OTHER
```

To restore, pass the backup's ID and the recovery key.

```console
$ arcane-cli admin backups restore $(arcane-cli admin backups list --agent 0 --json | jq -r '[.data[] | select(.trigger=="manual")][0].id') --agent 0 --force --recovery-key "$(cat ~/recovery-key)"

  ✓ Arcane system restore started

  Arcane will restart while the restore is applied; the server may be unavailable for a short time.
$ arcane-cli variables list --json | jq -r '.[].key'
MARK
$ docker ps --format '{{.Names}} {{.Status}}' --filter name=arcane
arcane Up 16 seconds
$ arcane-cli admin backups list --agent 0 --json | jq -r '.data[] | select(.trigger != "manager") | [.trigger, .status] | @tsv'
safety	succeeded
manual	succeeded
```

When checked right after the restore, Arcane's container had been restarted (the `Up` time is short). The variables were back to `MARK` from the time of the backup, and the `OTHER` added afterward was gone. Before restoring, Arcane takes a safety backup (`safety`) automatically.

Even if the key is stored in Arcane, the CLI always needs `--recovery-key`. Without it, the command was refused with `recovery key is required; pass --recovery-key`. Restoring from the screen was not tested.

A system restore replaces Arcane's current database, users, settings, destinations, and secret values with those from the time of the backup. It does not touch the project files, because a system backup does not contain them (confirmed in the source; the "System" section of the Schedules tab also says that projects are backed up with project backups). To protect your projects, also take a backup of each project.

### Find backups from another Arcane

If you lose the whole host, you should be able to find the backups by importing the original recovery key into a new Arcane and registering an S3 destination with the same bucket and the same prefix. `arcane-cli admin backups discover` looks for backups in the destination. `discover` on the same Arcane was run in [Backup destinations and the recovery key](README.md), but no second Arcane was set up, so this case was not tested.

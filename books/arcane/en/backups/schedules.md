# Back up on a schedule

A backup you press by hand is needed precisely on the day you forgot to take it. Arcane takes backups automatically at times you set in cron format, and you can set how many old ones to keep and delete the rest.

## A schedule for each volume

In the CLI, set it with `arcane-cli volumes backups policy update`. On screen, set it from "Add schedule" in the volume's "Backups" tab (creating one on screen was not tested). Here, to check the behavior in a short time, the schedule is every minute (`* * * * *`) and the number to keep is 2.

| Item | CLI option | Description |
|---|---|---|
| Enabled | `--enabled` | Turns the schedule on and off |
| Schedule | `--schedule` | A cron expression with five fields |
| Number to keep | `--retention` | The number of backups to keep. With 0, old backups are not deleted (confirmed in the source) |
| Destination | `--local` / `--s3` / `--s3-destination` | Local, S3, or both |
| Stop | `--stop-containers` | Stops the containers that use the volume during the backup |

```console
$ arcane-cli volumes backups create appdata --agent 0 > /dev/null
$ arcane-cli volumes backups policy update appdata --schedule '* * * * *' --retention 2 --enabled --local --agent 0

  ✓ Backup policies for volume appdata saved successfully

  Backup Policies: appdata
  S3 Available       false

┌──────────────────────────────────────┬─────────┬───────────┬───────────┬─────────────────┬───────┬────┬────────────────┐
│ ID                                   │ ENABLED │ SCHEDULE  │ RETENTION │ STOP CONTAINERS │ LOCAL │ S3 │ S3 DESTINATION │
├──────────────────────────────────────┼─────────┼───────────┼───────────┼─────────────────┼───────┼────┼────────────────┤
│ 8b29281e-7fec-429e-833b-4bfa9545fe76 │ Yes     │ * * * * * │ 2         │ No              │ Yes   │ No │                │
└──────────────────────────────────────┴─────────┴───────────┴───────────┴─────────────────┴───────┴────┴────────────────┘
$ arcane-cli volumes backups list appdata --agent 0 --json | jq -r '.data[] | [.trigger, .status, .createdAt[11:19]] | @tsv'
scheduled	succeeded	01:38:00
scheduled	succeeded	01:37:00
manual	succeeded	01:35:23
```

The schedule ran every minute, but what remains is only the newest two scheduled backups and the one taken by hand. The number to keep counts only backups taken by the schedule. A backup taken by hand does not count and is not deleted. The `STOP CONTAINERS` column of the table shows whether the containers are stopped for the backup.

### `--stop-containers`: stop the containers while backing up

An application that writes constantly, such as a database, can end up with an inconsistent snapshot if the backup is taken in the middle of a write (not tested). To stop the containers that use the volume only while the backup runs, add `--stop-containers` to the schedule.

```console
$ docker inspect user1 --format '{{.State.Status}} {{.State.StartedAt}}'
running 2026-12-10T01:38:38.872940614Z
$ arcane-cli volumes backups policy update appdata --schedule '* * * * *' --retention 2 --enabled --local --stop-containers --agent 0 > /dev/null
$ docker inspect user1 --format '{{.State.Status}} {{.State.StartedAt}}'
running 2026-12-10T01:39:11.253126498Z
```

The container stays `running`, but its start time (`StartedAt`) changed to a time after the scheduled time. This shows that it was stopped once for the backup and started again. The time it stays stopped is the time it takes to take the backup.

Whether a volume backup stops the containers is decided by the schedule's `--stop-containers`. Whether a backup taken by hand stops them was not checked. For project backups, the creation dialog on screen has a "Stop containers during backup" switch, which is on by default ([Restore projects and Arcane itself](restore.md)).

## Schedules that cover everything

When you have many volumes or projects, setting a schedule for each one is tedious. The "Schedules" tab of "Backups" under "System" has three sections: System, Projects, and Volumes. Use "Add schedule" in each to set a schedule that covers everything.

![The Schedules tab of Backups. The System, Projects, and Volumes sections are listed](../images/screen-backup-schedules.png)

The schedule for the system (Arcane's own data) is set in the CLI with `arcane-cli admin backups policies update`. The options are almost the same as those for volumes. A system backup needs a recovery key, so create the key first.

```console
$ arcane-cli admin backups recovery generate --save --agent 0 > /dev/null 2>&1
$ arcane-cli admin backups policies update --schedule '* * * * *' --retention 2 --enabled --local --agent 0

  ✓ Backup policies updated successfully

  System Backup Policies
  Recovery Key       Configured

┌──────────────────────────────────────┬─────────┬───────────┬───────────┬───────┬───────┬────────────────┬──────────┐
│ ID                                   │ ENABLED │ SCHEDULE  │ RETENTION │ LOCAL │ S3    │ S3 DESTINATION │ LAST RUN │
├──────────────────────────────────────┼─────────┼───────────┼───────────┼───────┼───────┼────────────────┼──────────┤
│ 5c8e4438-00bb-4e6c-8ad7-802d91ab2800 │ true    │ * * * * * │ 2         │ true  │ false │                │          │
└──────────────────────────────────────┴─────────┴───────────┴───────────┴───────┴───────┴────────────────┴──────────┘
$ arcane-cli admin backups create --agent 0 > /dev/null
$ arcane-cli admin backups list --agent 0 --json | jq -r '.data[] | select(.trigger != "manager") | [.trigger, .status, .createdAt[11:19]] | @tsv'
scheduled	succeeded	01:43:00
scheduled	succeeded	01:42:00
manual	succeeded	01:40:02
```

Here too, only the backups taken by the schedule are counted toward the two. The one taken by hand remained as it was.

For the Projects and Volumes schedules, there are three ways to choose the targets: `all`, `allowlist`, and `blocklist` (confirmed in the source). `allowlist` targets only the ones you select, and `blocklist` targets everything except the ones you select. Creating a schedule from the "Schedules" tab on screen was not tested.

## What happens to backups that are no longer managed

If you delete a schedule or a volume, the backups taken by that schedule are no longer managed by any schedule. The safety backups that Arcane takes automatically before a restore are treated the same way. Below the Schedules tab, the screen says "Backups of removed volumes or deleted schedules, and safety backups, are deleted after 7 days on this server." The number of days is set by `unmanagedBackupRetentionDays` in Settings (default: 7). With 0, these backups are not deleted. System backups are not deleted while no recovery key is set (both confirmed in the source). This deletion cannot be confirmed without waiting for the days to pass, so it was not run.

```console
$ arcane-cli settings list --agent 0 | grep -E 'unmanagedBackupRetentionDays'
│ unmanagedBackupRetentionDays          │ integer  │ 7                                                                                                │ default │ no     │
```

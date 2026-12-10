# Backup destinations and the recovery key

In [Inspect and protect volume contents](../volumes/README.md), a volume backup was taken. The "Backups" tab then showed a warning that `/backups` was not set up. Why a warning, when the backup had been taken? Because the backup existed only inside a Docker volume. Let's check where backups are kept.

## Prepare a destination

Backups are kept at `/backups` in Arcane's container. Unless you mount a host directory or a named volume there, Arcane creates a volume named `arcane-backups` and keeps them there.

![Where backups are kept. If a host directory is mounted at /backups, they go to the host's disk. Without a mount, they go to the Docker volume arcane-backups. S3-compatible storage is added as another destination](../images/backups-where.svg)

```console
$ arcane-cli volumes backups create appdata --agent 0

  ✓ Backup started for volume appdata
  ID                 appdata-1796861416328511962-14316d4f
  Status             running
  Destination        local
$ docker volume ls --format '{{.Name}}' | grep backups
arcane-backups
```

The backup is inside a volume managed by Docker. If Docker's data area breaks or the host's disk fails, the backup is lost together with Arcane's data. Keep the destination on another disk of the host, or on another server.

Add a mount to `/backups` to Arcane's `compose.yaml`.

```yaml
services:
  arcane:
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - arcane-data:/app/data
      - /home/alice/backups:/backups
```

There is also a way to mount a named volume. However, if you delete the named volume, the backups go with it. A host directory is easier to handle.

Mount it, and recreate Arcane's container.

```console
$ arcane-cli volumes backups create appdata --agent 0

  ✓ Backup started for volume appdata
  ID                 appdata-1796861433155205823-e0a00f69
  Status             running
  Destination        local
$ ls -l ~/backups
total 4
drwxr-xr-x    6 root     root          4096 Dec 10 00:10 volumes
$ ls ~/backups/volumes
config
data
index
keys
snapshots
```

A directory named `volumes` was created under `~/backups`. It holds the encrypted snapshots (the format is a [Rustic](https://rustic.cli.rs/) repository). The files are owned by root, not by the user set in `PUID`. To delete them from the host or move them elsewhere, you need root privileges.

Finish the mount before you take the first backup. If you add it later, the backups taken until then remain in the `arcane-backups` volume. Arcane keeps listing the records of the old backups, but it cannot find them in the new destination.

```console
$ arcane-cli volumes backups list appdata --agent 0

┌──────────────────────────────────────┬──────┬────────────────────────────────┬───────────┬─────────┬─────────────┬────────┐
│ ID                                   │ SIZE │ CREATED                        │ STATUS    │ TRIGGER │ DESTINATION │ FORMAT │
├──────────────────────────────────────┼──────┼────────────────────────────────┼───────────┼─────────┼─────────────┼────────┤
│ appdata-1796861433155205823-e0a00f69 │ 11 B │ 2026-12-10T00:10:33.155208833Z │ succeeded │ manual  │ local       │ rustic │
│ appdata-1796861416328511962-14316d4f │ 11 B │ 2026-12-10T00:10:16.328514653Z │ succeeded │ manual  │ local       │ rustic │
└──────────────────────────────────────┴──────┴────────────────────────────────┴───────────┴─────────┴─────────────┴────────┘
$ arcane-cli volumes backups restore appdata $(arcane-cli volumes backups list appdata --agent 0 --json | jq -r '.data[-1].id') --agent 0 --yes 2>&1 | grep -o 'recorded backup snapshot is unavailable'
recorded backup snapshot is unavailable
$ docker volume ls --format '{{.Name}}' | grep backups
arcane-backups
```

Restoring a backup taken before the mount (lower in the list) was refused with `recorded backup snapshot is unavailable`. The backup itself remains in the `arcane-backups` volume, but Arcane looks only at the new destination. This book did not test a way to restore an old backup after adding the mount.

## The recovery key

Arcane's backups are encrypted with a recovery key. Without the key, you cannot restore a backup. A volume backup could be taken even before the key was set. According to the documentation, such backups are encrypted with a password derived from `ARCANE_ENCRYPTION_KEY`, and when you set the key, Arcane tries to migrate to the new key. Keep the original `ARCANE_ENCRYPTION_KEY` at hand until you confirm that the migration has finished. This migration was not tested.

"Backups" under "System" shows the following message until you set the key: "Set up a recovery key before creating system backups."

![The Backups screen. A message urging you to set up the recovery key, and the list of backups taken](../images/screen-backups.png)

Create a key. With `--save`, Arcane stores the key it created.

```console
$ arcane-cli admin backups recovery generate --save --agent 0 | tee ~/recovery-out

  Generated Recovery Key
QBXTUX-X37CMW-NDJMVR-XA4ZIH-RCGR2Z-RYXG2S-NGS4YX-A3ZYEM

  ✓ Recovery key stored on the server

  Store this recovery key somewhere safe. Backups encrypted with it cannot be restored without it.
```

A 48-character key in eight groups of six characters was displayed. The displayed key was copied to `~/recovery-key`. The key in this example is a throwaway for verification. Keep a real key in a safe place outside Arcane. If you lose the key, you can never open the backups. The key stored in Arcane is used by backups that run on a schedule.

On screen, you can do the same from "Set up recovery key" in the message. To import a key created in another Arcane, use "Import recovery key" in "Actions".

### When you replace the key

If you regenerate the key, Arcane also re-encrypts the backups already taken with the new key. After that, the old key can no longer open them. In the next example, the key from before the regeneration is in `~/recovery-key`, and the key from after it is in `~/recovery-out`.

```console
$ arcane-cli admin backups create --agent 0 > /dev/null
$ arcane-cli admin backups recovery generate --save --agent 0 | tee ~/recovery-out

  Generated Recovery Key
BN26G7-YMEZM5-6ZLV7S-U5YSJV-32AYJ5-V7CRNX-AIUUDD-MHOC27

  ✓ Recovery key stored on the server

  Store this recovery key somewhere safe. Backups encrypted with it cannot be restored without it.
$ arcane-cli admin backups discover --local --recovery-key "$(cat ~/recovery-key)" --agent 0 2>&1 | grep -o 'failed to open system recovery repository'
failed to open system recovery repository
$ arcane-cli admin backups discover --local --recovery-key "$(grep -oE '[A-Za-z0-9]{6}(-[A-Za-z0-9]{6}){7}' ~/recovery-out)" --agent 0

  ✓ Discovered 0 backup(s)
```

Trying to open the destination with the first key failed with `failed to open system recovery repository`. The new key opened it (`discover` is a command that adds backups that are in the destination but not in Arcane's records to the records, and `0` means there was nothing to add). A backup you copied out before regenerating the key stays encrypted with the old key, so keep the old key too.

Only backups that remain in Arcane's records are re-encrypted. If you delete all the backup records and then regenerate the key, the re-encryption does not happen. The destination repository keeps the old key, and a backup attempted with the new key fails.

```console
$ for b in $(arcane-cli admin backups list --agent 0 --json | jq -r '.data[].id'); do arcane-cli admin backups delete $b --agent 0 --yes > /dev/null; done
$ arcane-cli admin backups recovery generate --save --agent 0 > /dev/null 2>&1
$ arcane-cli admin backups create --agent 0 > /dev/null
$ arcane-cli admin backups list --agent 0 --json | jq -r '.data[0] | [.status, (.error | capture("(?<m>No suitable key found for the given password)").m)] | @tsv'
failed	No suitable key found for the given password
```

`No suitable key found for the given password` appeared, and the new backup became `failed`. When this happens, delete `~/backups/system-recovery` on the host and take the backup again. The files are owned by root, so Docker was used here to delete them. The whole repository is deleted, so the old backups are lost.

```console
$ docker run --rm -v /home/alice/backups:/b alpine rm -rf /b/system-recovery
$ arcane-cli admin backups create --agent 0 > /dev/null
$ arcane-cli admin backups list --agent 0 --json | jq -r '.data[0] | [.status, .size] | @tsv'
succeeded	5071121
```

If you only want to replace the key, regenerate it without deleting the backups.

## Store backups in S3-compatible storage

To keep backups even if the host breaks, store them in S3-compatible storage. Arcane can use AWS S3 as well as S3-compatible servers. Here an S3-compatible server run locally (Zenko CloudServer) was used, with a bucket named `arcane-backups` created beforehand.

In "Backups" under "System", register a destination from "S3 Destinations" in "Actions". The fields are the name, endpoint, bucket, region, access key ID, secret access key, path prefix, whether to use SSL, and whether to use path style.

![The sheet for adding an S3 destination. Enter the name, endpoint, bucket, region, access key, path prefix, and the SSL and path style switches](../images/screen-s3-add.png)

Below the "Add destination" sheet is the message "Test this connection successfully before saving." and a "Test Connection" button.

In the CLI, register it as follows.

```console
$ arcane-cli admin backups s3 create --name offsite --endpoint http://10.89.77.2:9100 --bucket arcane-backups --region us-east-1 --access-key-id arcaneKey --secret-access-key arcaneSecret-2026 --force-path-style --use-ssl=false --prefix prod --agent 0 --yes

  ✓ S3 destination offsite created successfully

  S3 Destination Details
  ID                 a245ccbb-b6b0-4e5f-aaee-c71f6054b2a8
  Name               offsite
  Bucket             arcane-backups
  Region             us-east-1
  Endpoint           http://10.89.77.2:9100
  Prefix             prod
  Access Key ID      arcaneKey
  Secret Configured  true
  Use SSL            false
  Force Path Style   true
  Created            2026-12-10 00:11
$ arcane-cli admin backups s3 test offsite --agent 0

  ✓ S3 connection test succeeded
```

After registering, it appears in the list of destinations.

![The list of S3 destinations. The registered offsite is listed. "Add destination" at the upper right adds a new one](../images/screen-s3-destinations.png)

`s3 test` checks whether Arcane can connect to the destination. It writes a small object whose name starts with `.arcane-connection-test-` under the prefix, reads it back and compares the content, and deletes it (confirmed in the source). The access key needs permission to write, read, and delete. In this example, `--force-path-style` (path style) was specified to suit the local server.

Back up a volume to S3. Pass `s3` to `--destination` and the destination's ID to `--s3-destination`.

```console
$ arcane-cli volumes backups create appdata --destination s3 --s3-destination $(arcane-cli admin backups s3 list --agent 0 --json | jq -r '.data[0].id') --agent 0

  ✓ Backup started for volume appdata
  ID                 appdata-1796861495487142639-e9df856c
  Status             running
  Destination        s3
$ arcane-cli volumes backups list appdata --agent 0 --json | jq -r '.data[] | [.trigger, .status, .destination] | @tsv'
manual	succeeded	s3
$ curl -s --aws-sigv4 "aws:amz:us-east-1:s3" --user "arcaneKey:arcaneSecret-2026" "http://localhost:9100/arcane-backups?list-type=2" | grep -o '<Key>[^<]*</Key>' | sed 's/<[^>]*>//g' | cut -d/ -f1-2 | sort | uniq -c
    266 prod/arcane-volume-backups
```

Objects of the encrypted snapshot lined up under `arcane-volume-backups/` below the bucket prefix `prod` (the number to the left of `uniq -c` is their count). You can choose the destination from `local` (local only), `s3` (S3 only), and `local_s3` (both). A backup taken locally can be uploaded to S3 later with `volumes backups upload`. The uploaded one becomes `local_s3`.

```console
$ arcane-cli volumes backups create appdata --agent 0 > /dev/null
$ arcane-cli volumes backups upload $(arcane-cli volumes backups list appdata --agent 0 --json | jq -r '[.data[] | select(.destination=="local")][0].id') --s3-destination $(arcane-cli admin backups s3 list --agent 0 --json | jq -r '.data[0].id') --agent 0

  ✓ Backup appdata-1796861507739738597-685d0611 uploaded to S3 successfully
$ arcane-cli volumes backups list appdata --agent 0 --json | jq -r '.data[] | [.trigger, .destination] | @tsv'
manual	local_s3
manual	s3
```

System backups can also go to S3 with `--s3-destination`. To keep a local copy too, add `--local`. The next list shows only the backup taken in this section. The earlier backups were deleted before trying it.

```console
$ arcane-cli admin backups create --s3-destination $(arcane-cli admin backups s3 list --agent 0 --json | jq -r '.data[0].id') --local --agent 0 > /dev/null
$ arcane-cli admin backups list --agent 0 --json | jq -r '.data[] | [.trigger, .destination, .status] | @tsv'
manual	local_s3	succeeded
```

An S3 destination registered on the manager is also synced to remote agents (confirmed in the source). A destination that remaining backups or an enabled schedule use cannot be deleted.

If you put a system backup taken on the manager into S3, a backup record with the same ID is also created on the agent, and it is stored in S3. While the agent-side record remained on docker02, trying to delete the destination was refused with a 409, `S3 destination is in use: still referenced by environment docker02`. You cannot delete the agent-side record with `admin backups delete` in the CLI, because whatever you pass to `--agent`, the command points to the record of `--agent 0`. When the record was deleted with the API's `DELETE /api/agents/<agent ID>/backups/<backup ID>` (with `{}` as the body), the destination could be deleted too.

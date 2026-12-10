# Data and backups

A dump and a tar were taken and restored into a different database and a different directory, and another ARTEX was started. The login worked with the original password. There were 35 tasks, three skills, and 23 traffic records, the same as in the original ARTEX. Only one thing did not come back: the login tokens. Whether a backup is useful as a backup is not known until you restore it. The procedure in this chapter is the record of that rehearsal.

## What to keep

ARTEX's state is divided among four places.

| Place | Contents | If lost |
|---|---|---|
| PostgreSQL | Tasks, assets, findings, settings, the agents' prompts, LLM profiles (including API keys), MCP servers and tools, notification channels, the server's log, and LLM records. The administrator's password hash (`auth.password_hash` in `settings`) is also here | Almost everything |
| `data/` (`/app/data` in the container) | The working files of tasks and conversations, the records of the agents' exchanges, the traffic records (including the SQLite index and the CA), copies of traffic tied to findings, and archives. The contents are described in [Workspace: work with the working files](../system/workspace.md) | Working files, traffic, and archives |
| `skills/` (`/app/skills` in the container) | The skills made on the screen, and the bundled skills | Your own skills |
| `jwt.key` (`/app/jwt.key` in the container) | The key that signs login tokens | Everyone has to log in again |

`jwt.key` does not need to be kept. If it is gone, ARTEX makes a new key. Keep the other three.

PostgreSQL alone is not enough. Findings and copies of traffic hold together only as a pair of database rows and files in `data/`. The traffic records themselves are not in the database but in `data/traffic/_index/index.sqlite`. Take both at the same point in time.

How you take `skills/` depends on how ARTEX is started. The official Compose mounts the repository's `./skills` onto the container's `/app/skills`, so the host-side directory can be kept as it is. This book's `docker run` example mounted only `data/`.

```console
$ docker inspect artex --format '{{range .Mounts}}{{.Destination}}{{"\n"}}{{end}}'
/app/data
```

In this setup, `/app/skills` and `/app/jwt.key` are in the container's writable layer, so if you recreate the container (`docker rm`, then `docker run`), the skills made on the screen disappear. Mount `skills/` as well, or take it out with `docker cp` and keep it.

## Take the backup

Stop ARTEX, and then take the three. `pg_dump` can take a consistent copy even while ARTEX is running. The files in `data/`, however, are rewritten even while you copy them, and the traffic index's SQLite comes with `-wal` and `-shm` files. If you stop ARTEX first, the database and the files are from the same point in time.

```console
$ docker stop artex
artex
$ docker exec pg pg_dump -U artex -Fc artex > artex.dump
$ tar -czf data.tgz data
$ docker cp artex:/app/skills ./skills
$ docker start artex
$ wc -c artex.dump data.tgz
4493684 artex.dump
 133346 data.tgz
4627030 total
```

The verification environment's database was 51 tables and 25 MB. The largest is the LLM records (`llm_records`), at about 8.4 MB. `pg_dump -Fc` shrinks the whole 25 MB database to about 4.5 MB. `data/` was about 130 KB as a tar.gz, because only small tasks had been run.

If you run with Compose, the same operations are `docker compose stop artex`, `docker compose exec postgres pg_dump -U artex -Fc artex`, and `docker compose start artex`. This book did not run a Compose setup. `./data` and `./skills` are host-side directories, so they can be taken as they are with tar or `cp`.

## Restore

Restore into an empty database and an empty directory. Do not restore on top of the database and directories that the original ARTEX is using while it runs.

```console
$ docker exec pg psql -U artex -d postgres -c 'create database artex8'
$ docker exec -i pg pg_restore -U artex -d artex8 --no-owner < artex.dump
$ mkdir restore && tar -xzf data.tgz -C restore && cp -r skills restore/skills
$ docker run -d --name artex8 --network artex-net \
    -e ARTEX_PG_DSN='postgres://artex:change-me@pg:5432/artex8?sslmode=disable' \
    -v "$PWD/restore/data:/app/data" -v "$PWD/restore/skills:/app/skills" \
    artex:0.3.15-global.1
```

The startup log has a line saying that 35 tasks were loaded from the database. The signing key is created anew.

```console
$ docker logs artex8 2>&1 | grep -E '\[auth\]|reloaded'
2026/12/09 23:27:20 [auth] wrote new JWT key to /app/jwt.key
2026/12/09 23:27:20 [manager] reloaded 35 task(s) from PG
```

Login works with the original password, because the password hash is in the database. Tokens issued by the original ARTEX return `401`, because the signing key is different. Just log in again.

```console
$ curl -s -H "Authorization: Bearer $OLD_TOKEN" http://127.0.0.1:8787/api/tasks
{"error":"The token is invalid or has expired"}
$ curl -s -H "Authorization: Bearer $NEW_TOKEN" http://127.0.0.1:8787/api/tasks | jq '.tasks | length'
35
$ curl -s -H "Authorization: Bearer $NEW_TOKEN" http://127.0.0.1:8787/api/skills | jq -c '[.skills[].name]'
["api-recon","playwright-cli","scopesentry"]
```

In fact, these were called from inside the restored ARTEX's container with `docker exec artex8 curl …`. The counts in `/api/stats` were 23 traffic records, 2 assets, and 34 findings in the database, matching the original ARTEX. The order of the Workspace root was also the same.

Right after the restore, the new ARTEX is in the same state as the original and holds the same tasks. If you resume a paused task, it sends the same instructions to the same LLM. If the original ARTEX is running, stop one of the two before you use the other.

## Treat backups as secrets

The dump and the tar contain the following as they are.

- The LLM API keys are in the database's `llm_profiles` in plain text. In the verification environment, the `api_key` column was the string that had been set, as it was.
- The administrator's password is in as a bcrypt hash (60 characters beginning with `$2a$10$`).
- The API returns the `env` of MCP servers (the request headers of an `http`-type server are stored there too) in plain text. The notification channels' secrets are in the database too.
- `data/traffic/` and `data/evidence/` keep the traffic with targets without masking. `traffic/_ca/mitmproxy-ca.pem` holds the recording CA's private key.

Keep backups encrypted. Restrict the permissions of where they are stored, and keep a copy at a place other than the host that runs ARTEX. They contain traffic with targets, so if your contract with the client sets deadlines for storing or deleting data, apply the same rules to the backups.

## Capacity, and what keeps growing

As far as the source was searched, no mechanism that deletes automatically over time was found, either for the server's log (`server_logs`) or for the LLM records. Every process that deletes LLM records works per task: when a task is deleted (with the checkbox ticked), when a task is archived (the records move into the archive), and when you press "Delete task conversations" under "LLM records". What grows must be deleted by hand.

| What grows | How to delete it |
|---|---|
| Tasks' working files and records | "Delete" or "Archive" in the list ([Pause, resume, delete, and archive](../tasks/control.md)) |
| Traffic records | "Purge all" in Traffic, and deletion per host ([Traffic: record traffic as evidence](../results/traffic.md)) |
| LLM records | If you turn off "Recording" under "LLM records", no new ones accumulate. Delete the remaining ones with "Delete task conversations" or with the "LLM request/response records" checkbox when you delete a task. Records of conversation calls are not tied to a task, so neither removes them ([Tool runs and LLM records: investigate what happened afterwards](../results/audit.md)) |
| The server's log | "Clear" on the screen only clears the display, and the database's `server_logs` does not shrink. Delete old lines yourself (this book did not try it) ([Logs: read the server log](../system/logs.md)) |

## What to know

- Stop ARTEX when you take the backup. Align PostgreSQL and `data/` to the same point in time.
- Keep the three: PostgreSQL, `data/`, and `skills/`. If `jwt.key` is gone, you only have to log in again.
- Restore into an empty database and an empty directory. After restoring, check the login and the number of tasks.
- A backup contains the API keys, the traffic, and the CA's private key. Encrypt it and restrict its permissions.
- Take a backup before an update, too. A software update can rewrite the structure of the database ([Updating: self-update and rollback](update.md)).

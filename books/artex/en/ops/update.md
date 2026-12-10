# Updating: self-update and rollback

When the update-check API was called on a verification ARTEX that was connected to the internet, a single Korean error line came back. It means "the repository `Autumn-27/artex` does not yet have an official release". The new version is not in that repository; it is in `jiwoochris/artex-global`. The screen's update looks in the wrong place, so it cannot be used in the global edition.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/update/check?force=1' | jq -c .
{"arch":"amd64","boot_notice":"","current":"0.3.15-global.1","error":"저장소 Autumn-27/artex 에 아직 정식 릴리스가 없습니다","has_backup":false,"mode":"docker","os":"linux","repo":"Autumn-27/artex","rolled_back":false}
```

This call was made from inside the verification ARTEX's container. The "Version and Updates" card in "System settings" on the screen calls the same API ([System settings: global defaults](../system/settings.md)).

## The screen's update cannot change where it looks

The "Version and Updates" card is a mechanism that has ARTEX itself fetch the executable of a new version. The place it fetches from is a constant written into the source, and it cannot be changed in the settings. According to a comment in the source, it is fixed because making it configurable would give whoever can rewrite the settings a route to remote code execution.

That fixed destination is the original `Autumn-27/artex`. When this repository was checked from the host through GitHub's API on December 10, 2026, it was not found. The global edition's repository has a release.

```console
$ curl -s -o /dev/null -w '%{http_code}\n' https://api.github.com/repos/Autumn-27/artex/releases/latest
404
$ curl -s https://api.github.com/repos/jiwoochris/artex-global/releases/latest | jq -r '.tag_name, (.assets[].name)'
v0.3.15-global.1
artex-0.3.15-global.1-darwin-amd64.zip
artex-0.3.15-global.1-darwin-arm64.zip
artex-0.3.15-global.1-linux-amd64.zip
artex-0.3.15-global.1-linux-arm64.zip
artex-0.3.15-global.1-windows-amd64.zip
SHA256SUMS
```

In a verification environment that cannot reach the internet, the check fails at name resolution. The error sentence contains the URL that was queried, so the fixed repository can be read from it as it is.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/update/check?force=1' | jq -r .error
GitHub 에 접속하지 못했습니다(시스템 설정에서 전역 프록시를 설정할 수 있습니다): Get "https://api.github.com/repos/Autumn-27/artex/releases/latest": dial tcp: lookup api.github.com on 127.0.0.11:53: server misbehaving
```

Even if the repository were found, the update still could not be used. Whether an update is possible is decided by comparing the current version and the latest version as three numbers, `major.minor.patch`. `0.3.15-global.1` has four parts separated by `.`, so it cannot be read as a triple of numbers and cannot be compared. When the repository's `selfupdate` package was cut out and run as it is, the result was as follows.

```console
$ go run .
CompareVersions("0.3.15-global.1", "v0.3.16") = (0, false)
CompareVersions("0.3.15-global.1", "v0.3.15-global.2") = (0, false)
CompareVersions("0.3.15", "v0.3.16") = (-1, true)
CompareVersions("0.3.16", "v0.3.16") = (0, true)
```

The result of each combination is `(comparison result, whether the comparison was possible)`. Reading the source shows that when the versions cannot be compared, the check response sets `has_update` to `false`. After it has fetched a release, the apply API refuses with 400 and `현재 버전 "0.3.15-global.1" 은(는) 정식 릴리스 버전이 아니므로 원클릭 업데이트를 사용할 수 없습니다` (the current version is not an official release version, so the one-click update cannot be used). This book's environment cannot fetch a release, so this refusal was not seen.

In other words, the global edition's version numbering has a shape that the screen cannot update from, no matter what new version comes out. You update in one of the following two ways.

## How self-update works

Reading from the source, the screen's update proceeds in the following order. It does not work in the global edition, but if you know what is placed next to the executable, you will not be lost when you look at the directory.

| Stage | What happens |
|---|---|
| Check | `GET /api/update/check` looks up GitHub's latest official release. A result is cached for 30 minutes, and a failure for 2 minutes |
| Fetch | `POST /api/update/apply` fetches the zip for its own OS and CPU together with `SHA256SUMS`, and matches the hash. The destinations it may communicate with are limited to GitHub domains such as `github.com` |
| Place | The new executable that passed verification is placed next to the executable as `artex.new` (with `artex.new.sha256` attached). The marker file `artex.upgrade.json` is also written at this point. Then the process ends with exit code 75 |
| Swap | `start.sh` sees exit code 75 and starts again at once. The relaunched `artex` itself, at the very start, compares the hash of `artex.new` and actually runs it once as a trial (`start.sh` neither verifies nor swaps). If it passes, it moves the current `artex` aside to `artex.old` and swaps, and ends with 75 once more. If it does not pass, it discards `artex.new` and keeps running the current version |
| Confirm or roll back | Each time the swapped version starts, the marker's attempt count rises. If starts that ended before confirmation happen 3 times in a row, the next start automatically goes back to `artex.old` (the new version that did not work is kept as `artex.failed`). If it keeps running for 30 seconds after the HTTP listener starts, the marker is removed and the update is confirmed. `artex.old` remains |

Progress can be received from `GET /api/update/stream` (SSE). To roll back by hand, call `POST /api/update/rollback`, and it returns to `artex.old`. The verification environment's container had no `artex.old`, so the call was refused.

```console
$ curl -s -w ' [%{http_code}]\n' -X POST -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/update/rollback
{"error":"롤백할 이전 버전이 없습니다(/app/artex.old 없음)"}
 [400]
$ curl -s -w ' [%{http_code}]\n' -X POST -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/update/apply
{"error":"저장소 Autumn-27/artex 에 아직 정식 릴리스가 없습니다"}
 [502]
```

The error sentences that the API returns are in Korean. The screen's update works only in a setup where `start.sh`, which restarts the program, is running it. Under the screen's card, it also says to start the program with `start.sh`, and that if you run `artex` directly, it does not restart automatically after it exits. The Docker image makes `start.sh` its `ENTRYPOINT` (according to the Dockerfile).

In Docker, what the screen's update swaps is only the `artex` program. The tools inside the image, such as `nmap` and Playwright, are not updated. The swap is made to the container's writable layer, so if you recreate the container (with `docker compose up -d`, for example), it goes back to the version the image had. The card's notice says the same thing, and recommends `docker compose pull artex` and `docker compose up -d artex` if you want to upgrade the whole image.

## Method 1: replace the image

If you run with Compose, change the image tag to the new version and recreate only the `artex` container. The official image is `ghcr.io/jiwoochris/artex-global`, published with release tags (beginning with `v`, such as `v0.3.15-global.1`) and with `latest` (according to `release.yml`).

1. Before updating, take PostgreSQL, `data/`, and `skills/` by the procedure in [Data and backups](backup.md).
2. Write the new tag in `ARTEX_TAG` in `.env`. If you write nothing, it becomes `latest`.
3. Fetch the new image with `docker compose pull artex`.
4. Recreate only `artex` with `docker compose up -d artex`. Do not touch the PostgreSQL container.
5. Check the startup with `docker compose logs -f artex`.

PostgreSQL is left alone because the comment in `update.sh` says it is pinned to `postgres:16-alpine`, and a change of major version also risks incompatibility. If you leave the tag to `latest`, you must remember the tag to go back to yourself. If you write the tag in `.env`, the previous value is itself the tag to go back to.

The repository's `update.sh` is a script that performs this procedure interactively. When you run it, it asks which to do, "1) Update with Docker" or "2) Update locally" (the messages are in Korean). If you choose 1, it first asks whether to run `git pull --ff-only`, and then asks for the tag of the target image. When you enter a tag, it rewrites `ARTEX_TAG` in `.env` and runs `docker compose pull artex` and `docker compose up -d artex`. If there is no `.env`, it tells you to finish `./install.sh` first, and ends. It does not check whether there is an update, and runs these two every time.

The procedure in this section was written by reading `update.sh`, `docker-compose.yml`, and `.env.example`. It was not run. This book's verification environment runs with `docker run`, not Compose. Besides, at the time this book was written, the latest release of `jiwoochris/artex-global` was `v0.3.15-global.1`, the same as this book's version. There was no version to upgrade to.

After the update, check the version with `/api/health`.

```console
$ curl -s http://127.0.0.1:8787/api/health
{"ok":true,"service":"artex","version":"0.3.15-global.1"}
```

### The database structure is adjusted at every start

You do not run a separate database migration procedure. At every start, ARTEX runs `schema.sql`. It is written so that it gives the same result however many times it runs, with `ADD COLUMN` and `CREATE INDEX IF NOT EXISTS`, so starting a new version is itself the migration. The top of `update.sh` also says that a restart is the migration.

This migration only moves forward. No procedure for undoing it is provided. How this affects rolling back is covered in the "Roll back" section below.

## Method 2: rebuild from source

The "update locally" option of `update.sh` rebuilds the screen with Go 1.26 or later and `npm`, and builds a single binary with the screen embedded, using `go build -tags embedui`. After building, you restart the running `artex` process yourself. If there is no `npm`, only the backend without the screen is built.

If, as in this book's installation, you build the image with `Dockerfile.local` ([Installing ARTEX](../intro/install.md)), run the same `docker build` again with the source of the new tag, and recreate the container.

```console
$ docker build -f Dockerfile.local -t artex:NEW-TAG .
$ docker rm -f artex
$ docker run -d --name artex --network artex-net -p 127.0.0.1:8787:8787 \
    -e ARTEX_PG_DSN='postgres://artex:change-me@pg:5432/artex?sslmode=disable' \
    -v "$PWD/data:/app/data" -v "$PWD/skills:/app/skills" artex:NEW-TAG
```

The only thing added to the installation's `docker run` is the mount of `skills/`. The `/app/jwt.key` and `/app/skills` that were in the container's writable layer are gone after `docker rm`. The signing key is recreated, and the tokens that were logged in become unusable. Take `skills/` out before `docker rm`, by the procedure in [Data and backups](backup.md). A mounted directory hides the bundled skills that the image has, so the old `skills/` that you took out keeps being used even with the new version.

## Roll back

How you roll back depends on how you updated.

| Update method | How to roll back |
|---|---|
| Replacing the image | Return `ARTEX_TAG` to the previous tag, and run `docker compose up -d artex` |
| Rebuilding from source | Recreate the container from an image rebuilt with the previous tag |
| The screen's update | "Roll back to the previous version", or `POST /api/update/rollback` (does not work in the global edition) |

All of them only return the program to the previous version, and the database structure does not go back. The confirmation dialog of "Roll back" on the screen also warns that the database structure is not rolled back and that the previous version may not recognize data written by the new version. It is not guaranteed that the previous version runs on a database with the new structure. If it does not run, restore the backup you took before the update into an empty database and directory by the procedure in [Data and backups](backup.md). That is what the backup before an update is taken for.

## What to know

- The screen's "Update now" cannot be used in the global edition. The update source is fixed to the original repository, and the version number cannot be compared either.
- Update by replacing the image or by rebuilding from source.
- Take a backup before updating. Changes to the database structure only move forward and cannot be undone.
- If you recreate the container, decide in advance how to handle `skills/` and `jwt.key`.

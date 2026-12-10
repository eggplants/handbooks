# Move a project to another host, or export it

You want to move `notes`, a note-serving service that has been running on docker01, to docker02. You want to bring along not only the container settings but also the article data in the volume. Arcane has two ways to do this: the manager relays a copy from host to host, or you export the project to a file first. [Manage other hosts](../agents/README.md) explains how to register docker02 as an agent. Here it is already registered.

## Copy to another host

`notes` is an nginx that has the Compose volume `notes_data` attached at `/usr/share/nginx/html`. On Docker, the volume's actual name is `notes_notes_data`, with the project name in front. One `index.html` was placed in the volume.

```console
$ docker exec notes-web-1 sh -c 'echo "hello from docker01" > /usr/share/nginx/html/index.html'
$ curl -s localhost:8200
hello from docker01
```

On screen, choose "Copy or Move" from the project's "Actions" menu or from the menu of a row in the list. In the CLI, use `arcane-cli projects copy`. Pass the destination host's agent ID to `--to`.

```console
$ arcane-cli projects copy notes --agent 0 --to "$(arcane-cli agents list --json | jq -r '.data[]|select(.name=="docker02")|.id')" --volumes --yes | tee copy.log

  ✓ Started copy of project notes to agent 955bd902-65f3-4ec5-b656-42a7f790e624
  Activity           project-transfer-01a25d48-c591-7a32-b2f8-62cb848619ca

  Progress is in the activity log: arcane activities get project-transfer-01a25d48-c591-7a32-b2f8-62cb848619ca --agent 0
```

The command returns right away. The actual work proceeds in the background as an "activity" (a record of a long-running operation; see [Find out what happened](../events/README.md)). `project-transfer-…` in the output is the ID of that activity. Pass it to `activities get` to read the progress.

```console
$ arcane-cli activities get "$(grep -o 'project-transfer-[0-9a-f-]*' copy.log | head -n 1)" --agent 0 | tail -n 9
2026-12-10T00:09:40Z [info] Stopping the source project so its volume data is consistent
2026-12-10T00:09:40Z [info] Exporting the project and its volumes on the source environment
2026-12-10T00:09:40Z [info] Starting the source project again
2026-12-10T00:09:41Z [info] Copying the project and its volumes (1.206KiB)
2026-12-10T00:09:41Z [info] Copied the project and its volumes (1.206KiB)
2026-12-10T00:09:41Z [info] Project notes created on the target environment (stopped)
2026-12-10T00:09:41Z [info] Deploying the project on the target environment
2026-12-10T00:09:42Z [success] Project copied to environment 955bd902-65f3-4ec5-b656-42a7f790e624 as notes; 1 volume(s) copied; target running; source running
2026-12-10T00:09:42Z [success] Project copied to environment 955bd902-65f3-4ec5-b656-42a7f790e624 as notes; 1 volume(s) copied; target running; source running
```

The log shows that the source project is stopped so the volume can be exported, then restarted, and then created and started at the destination. With `--volumes`, the source project is stopped only while the export runs, so that the contents of the volume are copied in a consistent state.

Check on the destination, docker02.

```console
$ docker ps --format 'table {{.Names}}\t{{.Ports}}'
NAMES                PORTS
notes-web-1          0.0.0.0:8200->80/tcp, [::]:8200->80/tcp
optimistic_feynman
arcane-agent
$ curl -s localhost:8200
hello from docker01
```

The `index.html` written on docker01 is in docker02's volume as it was. `optimistic_feynman` is a helper container that Arcane created (explained in a later section).

If the destination already has a project or a volume with the same name, the preflight check refuses the copy. For example, copying to a host that already has `notes` prints the following, and nothing runs.

```text
error: A project or Compose stack named notes already exists on the target environment.
error: Volume notes_notes_data already exists on the target environment.
project copy notes blocked by preflight checks
```

`copy` leaves the source as it is. To remove the source and fully move the project, use `arcane-cli projects move`. `move` was not tested. `--name` changes the project's name at the destination. `--start` decides whether to start the project at the destination. If you omit it, the project starts only when the source was running (according to the CLI's help; the only case run here is one where the source was running).

## Export to a file

When you cannot connect the hosts to the same manager, or when you want to keep a project locally, export it to a file.

```console
$ arcane-cli projects export notes ~/notes.tar.gz --agent 0 --stop --all-volumes

  ✓ Saved /home/alice/notes.tar.gz (1.2 KiB)
$ tar tzf ~/notes.tar.gz
arcane-project.json
project.tar.gz
volumes/notes_data.tar.gz
```

The archive consists of the project's files (`project.tar.gz`), the project's information (`arcane-project.json`), and the contents of the volumes (`volumes/`). `--stop` stops the project during the export and restarts it afterward. If you do not export volumes, omit `--all-volumes`. To include only some volumes, pass the volume's Compose key (`notes_data`) to `--volume`. "Export" on screen lets you choose the same items.

Import the exported file with the "Import" button in the list or with `arcane-cli projects import` in the CLI. In the following example, docker02's `notes` and its volume, created by the copy, were deleted before importing.

```console
$ arcane-cli projects import ~/notes.tar.gz --agent "$(arcane-cli agents list --json | jq -r '.data[]|select(.name=="docker02")|.id')" --name notes --start

  ✓ Project notes imported and started
  ID                 6b25dc5b-eb69-4ebf-80a9-7f4d5f84865b
$ curl -s localhost:8200
hello from docker01
```

The project's name is set with `--name`. What name is used when it is omitted was not tested. The imported volume is also created with the contents it had when exported.

## The helper container for volume contents

After you copy a volume, you may find a container of the image `ghcr.io/getarcaneapp/tools` on the destination host. It keeps running with `sleep infinity`. This is a helper that Arcane creates to read and write the contents of volumes, and it has the label `com.getarcaneapp.volume-helper`. It does not appear in Arcane's Containers list. It appears in `docker ps`, but you do not need to delete it. Arcane cleans it up ten minutes after it stops being used ([Inspect and protect volume contents](../volumes/README.md)).

```console
$ docker ps --filter label=com.getarcaneapp.volume-helper --format '{{.Image}}\t{{.Command}}'
ghcr.io/getarcaneapp/tools:latest	"sleep infinity"
```

While the helper is running, it holds the volume. If you try to delete that volume with the host's `docker volume rm`, it is refused with "volume is in use". Two containers use it: the helper and the project's container. When you delete from Arcane's screen or with `arcane-cli volumes delete`, Arcane first removes the helper container and then tries to delete the volume. Even so, while the project's container is running, the deletion fails with a 409 for the same reason. If you `down` the project and then delete the volume, the remaining container is gone too.

```console
$ docker volume rm notes_notes_data
Error response from daemon: remove notes_notes_data: volume is in use - [f77a0d3c78f6f800f70c34c29190c827228ce0096751fb17284cc31052779283, 27c1b85590d7e97eb00389bdaf2ab36cb834837f8cbc23f3fbf96d7c35306f3c]
$ arcane-cli volumes delete notes_notes_data --agent "$(arcane-cli agents list --json | jq -r '.data[]|select(.name=="docker02")|.id')" --yes

  Error
  failed to delete volume: request failed with status 409: {"$schema":"http://10.89.77.2:3552/api/api/ErrorModel.json","title":"Conflict","status":409,"detail":"Failed to delete volume: failed to remove volume: Error response from daemon: remove notes_notes_data: volume is in use - [27c1b85590d7e97eb00389bdaf2ab36cb834837f8cbc23f3fbf96d7c35306f3c]"}
$ arcane-cli projects down notes --agent "$(arcane-cli agents list --json | jq -r '.data[]|select(.name=="docker02")|.id')"

  ✓ Project notes stopped successfully
$ arcane-cli volumes delete notes_notes_data --agent "$(arcane-cli agents list --json | jq -r '.data[]|select(.name=="docker02")|.id')" --yes

  ✓ Volume notes_notes_data deleted successfully
$ docker ps -a --format '{{.Names}}'
arcane-agent
```

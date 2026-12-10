# Operate containers

There is a container that has been running with `docker run` since long before you installed Arcane. Call it `solo`. It may seem that the `docker` command is enough for handling containers, but once you have two hosts, you have to keep checking which host's `docker logs` you are looking at.

## Containers that are already running appear in the list

On the host, run `docker run` as usual. Do nothing in Arcane.

```console
$ docker run -d --name solo -p 8300:80 --restart unless-stopped nginx:alpine
74c68134059dfc888d2ca0c3dd9dea2ec34f0db0c268fb080ac6aed17cefb15b
$ arcane-cli containers list --agent 0 | grep -E "NAME|solo"
│ ID           │ NAME            │ IMAGE                               │ STATE   │ STATUS                    │
│ 74c68134059d │ solo            │ nginx:alpine                        │ running │ Up 8 seconds              │
```

Within a few seconds, this container appears in Arcane's Containers list. A container that belongs to a Compose project gets a tag with the project name next to its name. `solo` has none. Arcane manages every container that the host's Docker knows about, not only the containers it started. The helper containers that Arcane creates itself do not appear in the list ([Move a project to another host, or export it](../projects/transfer.md)).

## The tabs of the detail screen

Click a container name in the list to open its detail screen. The tabs are in this order.

| Tab | Content |
|---|---|
| Overview | The image, uptime, IP address, ID, restart policy, published ports, and command. The "Auto-Update" switch is here too |
| Metrics | CPU, memory, and network usage |
| Processes | The processes running inside the container. Updated every few seconds |
| Logs | The logs |
| Shell | A shell in the browser |
| Environment | The list of environment variables |
| Labels | The labels |
| Networks | The networks the container is connected to, and its IP addresses there |
| Compose | Appears only for containers that belong to a Compose project. Opens that project's `compose.yaml` |
| Inspect | The content of `docker inspect` |

The Logs tab shows no logs just by opening it. Press the play button at the upper right, and log retrieval starts.

![The Logs tab. CPU and memory usage are at the top, and the logs are below](../images/screen-container-logs.png)

The buttons at the upper right of the logs also let you set the number of lines, search, and download. The Shell tab connects to the container's `sh` in the browser. You can choose the type of shell and the user to run as. You can do the same as `docker exec -it` without connecting to the host over SSH.

## The Actions menu and the project's state after a stop

The upper right of the detail screen has "Stop", "Restart", and the "Actions" menu.

![The Actions menu of solo. It has Lifecycle, Deploy, Manage, and Danger zone items](../images/screen-container-menu.png)

- "Pause": freezes all processes of the container (`docker pause`)
- "Redeploy": pulls the image and recreates the container
- "Edit": rewrites the container's settings. This item does not appear for containers of a Compose project
- "Commit": creates a new image from the state of the running container
- "Kill": sends a signal to the container's main process (`docker kill`)
- "Remove": deletes the container

Except for stopping, the menu items were not tested. If you stop a container that belongs to a Compose project from Arcane, the project's state reflects it.

```console
$ arcane-cli containers stop shop-cache-1 --agent 0

  ✓ Container shop-cache-1 stopped successfully
$ arcane-cli projects list --agent 0 | grep -E "NAME|shop"
│ ID                                   │ NAME  │ STATUS            │ SERVICES │ RUNNING │ CREATED              │
│ 0cd832f3-4076-4150-806e-281654a5a851 │ shop  │ partially running │ 2        │ 1       │ 2026-12-09T23:45:29Z │
$ arcane-cli containers start shop-cache-1 --agent 0

  ✓ Container shop-cache-1 started successfully
```

A project with one of its two services stopped becomes "partially running".

## Rewrite a container's settings

You want to change `solo`'s published port from `8300` to `8301` and add a memory limit. You can change them in a form with "Edit" in the "Actions" menu of the detail screen. In the CLI, `arcane-cli containers edit` prints the editable settings as JSON.

```console
$ arcane-cli containers edit solo --agent 0 > solo.json
$ jq '.hostConfig | {portBindings, restartPolicy, memory}' solo.json
{
  "portBindings": {
    "80/tcp": [
      {
        "hostPort": "8300"
      }
    ]
  },
  "restartPolicy": {
    "name": "unless-stopped",
    "maximumRetryCount": 0
  },
  "memory": 0
}
```

Rewrite the JSON and pass it with `-f`, and the container is recreated with those settings.

```console
$ jq '.hostConfig.portBindings["80/tcp"][0].hostPort="8301" | .hostConfig.memory=268435456' solo.json > solo-edit.json
$ docker ps --format '{{.ID}} {{.Names}} {{.Ports}}' --filter name=solo
74c68134059d solo 0.0.0.0:8300->80/tcp, [::]:8300->80/tcp
$ arcane-cli containers edit solo --agent 0 -f solo-edit.json --yes

  ✓ Container solo edited successfully
  New ID             7e110c454fb013d6d65281611f2d164363cf5c3d3ef0620093fe8b80b2e8acc2
$ docker ps --format '{{.ID}} {{.Names}} {{.Ports}}' --filter name=solo
7e110c454fb0 solo 0.0.0.0:8301->80/tcp, [::]:8301->80/tcp
$ docker inspect solo --format '{{.HostConfig.Memory}} {{.HostConfig.RestartPolicy.Name}}'
268435456 unless-stopped
```

The container's ID changed, and the port and the memory limit are new. The restart policy remains. Because the container is recreated, files written inside the container are lost. Keep data in a volume.

Do not rewrite the container of a Compose project this way. Fix `compose.yaml` and redeploy the project ([Edit files and apply the changes](../projects/edit.md)).

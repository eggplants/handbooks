# Edit files and apply the changes

Start from a running `shop` (two services, `web` and `cache`). You want to publish the nginx of `web` on the host's port `8081` instead of `8080`. Fixing one line of `compose.yaml` is enough. In Arcane, however, editing the file and applying the change to the running containers are separate operations.

## Edit in the on-screen editor

Open the "Configuration" tab on the project's detail screen, and you see the list of the project's files and an editor. The list has only `compose.yaml`. Change the `ports` line to `"8081:80"` in the editor, and "Unsaved changes" appears at the upper right, together with the "Reset" and "Save" buttons.

![The Configuration tab with compose.yaml edited. "Unsaved changes" and the Reset and Save buttons appear at the upper right](../images/screen-project-edit.png)

Press "Save", and the `compose.yaml` on the host is rewritten. Editing it in an editor on the host, without the screen, gives the same result. Here the same change as the on-screen save is made with `sed`.

```console
$ docker ps --format 'table {{.Names}}\t{{.Ports}}\t{{.Status}}'
NAMES             PORTS                                                   STATUS
shop-web-1        0.0.0.0:8080->80/tcp, [::]:8080->80/tcp                 Up 6 seconds
shop-cache-1      6379/tcp                                                Up 6 seconds
hook              0.0.0.0:9000->9000/tcp, [::]:9000->9000/tcp             Up 2 minutes
s3                0.0.0.0:9100->8000/tcp, [::]:9100->8000/tcp             Up 2 minutes
arcane            0.0.0.0:3552->3552/tcp, [::]:3552->3552/tcp             Up 20 minutes
legacy2-cache-1   6379/tcp                                                Up 21 minutes
dex               0.0.0.0:18085->18085/tcp, [::]:18085->18085/tcp         Up 30 minutes
wiki-web-1        0.0.0.0:8300->80/tcp, [::]:8300->80/tcp                 Up 35 minutes
gitea             2222/tcp, 0.0.0.0:3000->3000/tcp, [::]:3000->3000/tcp   Up 2 hours
registry          0.0.0.0:5000->5000/tcp, [::]:5000->5000/tcp             Up 3 hours
$ cd ~/arcane/projects/shop
$ sed -i 's/8080:80/8081:80/' compose.yaml
$ grep 8081 compose.yaml
      - "8081:80"
$ docker ps --format 'table {{.Names}}\t{{.Ports}}\t{{.Status}}'
NAMES             PORTS                                                   STATUS
shop-web-1        0.0.0.0:8080->80/tcp, [::]:8080->80/tcp                 Up 6 seconds
shop-cache-1      6379/tcp                                                Up 7 seconds
hook              0.0.0.0:9000->9000/tcp, [::]:9000->9000/tcp             Up 2 minutes
s3                0.0.0.0:9100->8000/tcp, [::]:9100->8000/tcp             Up 2 minutes
arcane            0.0.0.0:3552->3552/tcp, [::]:3552->3552/tcp             Up 20 minutes
legacy2-cache-1   6379/tcp                                                Up 21 minutes
dex               0.0.0.0:18085->18085/tcp, [::]:18085->18085/tcp         Up 30 minutes
wiki-web-1        0.0.0.0:8300->80/tcp, [::]:8300->80/tcp                 Up 35 minutes
gitea             2222/tcp, 0.0.0.0:3000->3000/tcp, [::]:3000->3000/tcp   Up 2 hours
registry          0.0.0.0:5000->5000/tcp, [::]:5000->5000/tcp             Up 3 hours
```

The file now says `8081`, but the running container still uses `8080`. Saving alone does nothing to a running container. The project's "Services" tab shows `8081`. The tab builds its ports from the file's contents, so it does not necessarily match the actual state of the container.

## Apply the changes with "Redeploy"

To apply a change in the file to the containers, press "Redeploy". A confirmation dialog appears.

```console
$ docker ps --format 'table {{.Names}}\t{{.Ports}}\t{{.Status}}'
NAMES             PORTS                                                   STATUS
shop-web-1        0.0.0.0:8081->80/tcp, [::]:8081->80/tcp                 Up Less than a second
shop-cache-1      6379/tcp                                                Up 10 seconds
hook              0.0.0.0:9000->9000/tcp, [::]:9000->9000/tcp             Up 2 minutes
s3                0.0.0.0:9100->8000/tcp, [::]:9100->8000/tcp             Up 2 minutes
arcane            0.0.0.0:3552->3552/tcp, [::]:3552->3552/tcp             Up 21 minutes
legacy2-cache-1   6379/tcp                                                Up 21 minutes
dex               0.0.0.0:18085->18085/tcp, [::]:18085->18085/tcp         Up 30 minutes
wiki-web-1        0.0.0.0:8300->80/tcp, [::]:8300->80/tcp                 Up 35 minutes
gitea             2222/tcp, 0.0.0.0:3000->3000/tcp, [::]:3000->3000/tcp   Up 2 hours
registry          0.0.0.0:5000->5000/tcp, [::]:5000->5000/tcp             Up 3 hours
```

Only `shop-web-1` was recreated, and its port became `8081`. `shop-cache-1` keeps running as it is, because its configuration did not change. Redeploy recreates only the containers of services that changed. If nothing changed, the container IDs stay the same.

If you press "Redeploy" while there are unsaved changes, a dialog first asks whether to save. Choose "Save & Redeploy" to save and apply in one step.

The buttons that operate a project work as follows.

| Button | What it does |
|---|---|
| Up | Starts a stopped project. It is the same as `docker compose up -d` and creates the containers if they do not exist |
| Down | Stops and removes the containers. Volumes remain |
| Restart | Restarts the containers. Changes in the file are not applied |
| Redeploy | Pulls images according to the pull policy and recreates the containers that changed. Changes in the file are applied |

Pressing "Restart" after changing the port did not change the port. To apply a change in the file, use "Redeploy", or run "Down" and then "Up".

### Choose how the changes are applied

Press `▼` to the right of "Redeploy" to choose how the changes are applied.

![The menu opened with the ▼ to the right of Redeploy. It lists the pull policy, force recreate, removing orphan containers, recreating volumes, and watching output](../images/screen-deploy-options.png)

- "Default Deploy Pull Policy": chooses when to pull images. "Missing" is `missing`, which pulls an image only if it is not present locally. "Always" pulls every time, and "Never" does not pull. The default comes from "Default Deploy Pull Policy" in Settings, and its initial value is `missing` (confirmed in the source)
- "Force recreate containers": recreates all containers even if nothing changed
- "Remove orphan containers": deletes the containers of services that are not in `compose.yaml` (the equivalent of `--remove-orphans`)
- "Recreate changed volumes (data loss)": recreates volumes whose definition changed. The data in them is lost
- "Watch output": shows the output of the run on screen while it proceeds

## The editor's validation

The editor checks what you write against the Compose schema. The bar at the top shows the number of errors and warnings. If you write a value as a number where a list is expected, as in `ports: 8080`, the line is marked as a warning.

![The editor after trying to save with a number written for ports. The line is marked with a warning, and the lower right shows that saving failed](../images/screen-project-invalid.png)

This check does not find every mistake. It did not flag `image` misspelled as `imge`. When you save, the server checks whether the content can be read as a Compose file, and refuses to save content it cannot read. In the example above, it printed "invalid compose file: services.web.ports: invalid type int for port", and the file stayed as it was.

## Add files and the "Workspace" switch

The buttons above the list let you create a "New File" or "New Folder" and "Upload File". `compose.yaml` has a lock mark (its meaning was not checked). When you create a `.env`, it is added to the list ([Environment variables and variable files](variables.md)). The largest file the editor can open is set by the `projectWorkspaceMaxFileSizeMb` setting (default: 10 MB; its name in the interface was not checked).

If you turn off the "Workspace" switch on the "Configuration" tab, the screen changes to one without the file list. Below the `compose.yaml` editor, fields appear for "Add override file" and "Add .env file". The screen reads the files on disk every time it opens, so changes you made in an editor on the host are displayed as they are.

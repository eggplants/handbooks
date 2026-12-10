# Convert `docker run` to Compose

You want to manage a service whose README says `docker run -d --name wiki -p 8100:80 ...` with Arcane. If you paste a `docker run` command, Arcane converts it to a `compose.yaml`.

## Paste a command and convert it

On the new-project screen, press `▼` to the right of "Create Project" at the upper right and choose "Convert from Docker Run". Paste the `docker run` command into the input field.

![The Docker Run to Compose Converter dialog, with a command pasted into the input field](../images/screen-convert-dialog.png)

Press "Convert to Compose", and the dialog closes and the `compose.yaml` is loaded into the new-project screen. The service name (here `wiki`) becomes the project name. Environment variables passed with `-e` are also written out to `.env`.

![The new-project screen with the converted compose.yaml loaded](../images/screen-convert-result.png)

`-p`, `-v`, `-e`, `--restart`, and `--name` were each converted to the matching item. `--cpus` and `--memory` went into `deploy.resources.limits`. The conversion can also be done through the same API that the screen calls, but conversion through the API was not tested.

## Named volumes become `external`

The result has two points to watch. The first is the volume. The named volume `-v wiki_data:/data` was declared `external: true` at the end of `compose.yaml`. Compose does not create an `external` volume. It uses one that already exists. If the volume does not exist, "Up" on screen and `projects up` in the CLI both fail like this:

```console
$ arcane-cli projects up wiki --agent 0

  Error
  failed to start project: failed to deploy project: external volume "wiki_data" not found
```

When you want to carry over, as it is, the volume you used with `docker run`, this behavior is convenient. If a new volume is fine, create it first with `docker volume create wiki_data`. Removing the `external: true` line was not tested. If you remove it, Compose should create a different volume, with the project name in front of the name, and the `wiki_data` you used with `docker run` would not be carried over.

```console
$ docker volume create wiki_data
wiki_data
$ arcane-cli projects up wiki --agent 0
 Network wiki_default Creating
 Network wiki_default Created
 Container wiki Creating
 Container wiki Created
 Container wiki Starting
 Container wiki Started
 Container wiki Waiting
 Container wiki Healthy

  ✓ Project wiki started successfully
```

The second point is to reread the resulting `compose.yaml` before you press "Create Project". For example, `--health-cmd "curl -f localhost"` was written as the string `test: curl -f localhost` in `healthcheck`.

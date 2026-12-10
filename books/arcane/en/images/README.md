# Pull and build images

Every time you run a project, images accumulate on the host. With two hosts, which images are on which host? Which ones are in use right now? You do not need to log in with `ssh` and type `docker images`. Arcane's Images screen shows it.

## Check which images are in use in the list

Open Images in the sidebar, and the images of all hosts are in one table.

![The Images list. It has an Agent column, and the images of docker01 and docker02 are listed](../images/screen-images-list.png)

Among the table's columns, these are specific to Arcane:

- "Agent": the host that has the image. If `nginx` is on both docker01 and docker02, it also takes two rows
- "Status": "In Use" if a container references the image, otherwise "Unused"
- "Updates": whether an update is available. [Detect image updates and apply them](../updates/README.md) explains how it works
- "Vulnerabilities": the vulnerability scan result. Until the image is scanned, it shows "Not scanned" ([Scan for vulnerabilities](../ops/vulnerability.md))

In the CLI, you choose one host with `--agent` and can pull out just the fields you need from the JSON.

```console
$ arcane-cli images list --agent 0 --json | jq -r '.data[] | [.repo, .tag, .inUse] | @tsv'
<none>	<none>	false
<none>	<none>	false
<none>	<none>	false
<none>	<none>	false
<none>	<none>	false
<none>	<none>	false
alpine	3.19	false
alpine	3.20	false
alpine	latest	false
busybox	1.36	false
dexidp/dex	v2.45.1	true
ghcr.io/getarcaneapp/manager	v3.2.1	true
ghcr.io/getarcaneapp/tools	latest	false
ghcr.io/rustic-rs/rustic	v0.12.0	false
gitea/gitea	1-rootless	true
localhost:5000/acme/web	1	false
localhost:5000/acme/web	<none>	false
nginx	alpine	true
python	3-alpine	true
redis	alpine	true
```

The CLI's list returns at most 20 items at a time, so this output is only a part of the list ([Operate with the CLI](../cli/README.md)).

## Pull an image

Press "Pull Image" at the upper right, and a sheet opens where you enter the host to pull to, the image name, and the tag. Whether an empty tag becomes `latest` was not tested.

![The Pull Image sheet. Enter the agent, the image name, and the tag](../images/screen-pull-image.png)

In the CLI, pass an image reference to `arcane-cli images pull`.

```console
$ arcane-cli images pull alpine:3.19 --agent 0

  Pulling image: alpine:3.19
  3.19: Pulling from library/alpine
  Digest: sha256:6baf43584bcb78f2e5847d1de515f23499913ac9f12bdf834811a3145eb11ca1
  Status: Image is up to date for alpine:3.19

  ✓ Image pulled successfully
```

This image is already on the host, so the output says `Image is up to date` and nothing is pulled.

## Store credentials for a private registry

An internal registry, `localhost:5000`, has an image `acme/web:1` that needs a user name and password. If you pull without credentials, both the Docker command and Arcane are refused for the same reason.

```console
$ docker pull localhost:5000/acme/web:1
Error response from daemon: failed to resolve reference "localhost:5000/acme/web:1": pull access denied, repository does not exist or may require authorization: authorization failed: no basic auth credentials
```

Arcane's `images pull` also failed with the same `no basic auth credentials`. Running `docker login` on the host did not change the result. Arcane pulls with credentials that it keeps itself. Press "Add Registry" under "Registries", below Images in the sidebar.

![The Add Registry sheet. Enter the registry type, the URL, the user name, the token, the repository names, and so on](../images/screen-registry-add.png)

| Item | Description |
|---|---|
| Registry Type | "Generic (Docker / OCI)" or AWS ECR. For ECR, enter an access key and a region. If you leave the keys empty, the host's IAM role is used |
| Registry URL | A host name such as `ghcr.io` or `registry.example.com`. Empty, or `docker.io`, means Docker Hub |
| Username/Key, Token | A password or an access token |
| Repository Names | One per line. They become the choices when you push a built image |
| Allow Insecure Connection | Connects to an HTTP registry. This example uses HTTP, so it was enabled |

ECR, the Docker Hub settings, and "Push" were not tested.

You can also register a registry and test the connection in the CLI. A token written on the command line stays in the shell history. Enter real credentials on screen instead.

```console
$ arcane-cli registries create --url localhost:5000 --username alice --token 'Registry-pass-1' --insecure --description "team registry"

  ✓ Registry created successfully

  Registry Details
  ID                 d4795258-853a-4064-bfd7-125d0a55139b
  URL                localhost:5000
  Username           alice
  Type               generic
  Enabled            true
  Insecure           true
$ arcane-cli registries test $(arcane-cli registries list --json | jq -r '.data[0].id')

  ✓ Registry connection test successful
$ arcane-cli images pull localhost:5000/acme/web:1 --agent 0

  Pulling image: localhost:5000/acme/web:1
  1: Pulling from acme/web
  Digest: sha256:fce2b71d84902b403d4049ba71a7d04131a6f22e9d3229bca6bbd9e9bb367b3e
  Status: Downloaded newer image for localhost:5000/acme/web:1

  ✓ Image pulled successfully
```

After registering, the pull went through. The list shows how many times images were pulled from that registry in the "Pull Usage" column.

![The registries list. localhost:5000 is enabled, and the number of pulls is shown](../images/screen-registries.png)

## Build an image

You can build an image from a `Dockerfile` in Arcane. Put the build materials in `buildsDirectory` (default: `/builds`) inside Arcane's container. You can change this location per host under "Builds" in Settings. Add a mount of a host directory to Arcane's `compose.yaml`. In this example it is mounted at `/builds`.

```yaml
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - arcane-data:/app/data
      - /home/alice/arcane/projects:/home/alice/arcane/projects
      - /home/alice/builds:/builds
```

Put a `Dockerfile` and an `index.html` in `~/builds/site` on the host.

```console
$ ls ~/builds/site
Dockerfile
index.html
```

On screen, open "Builds" under Images in the sidebar. Choose "Workspace folder" under "Source", and from "Choose folder", pick a folder under `/builds`.

![The build screen. Specify the build context, the agent, and the image tags, and the build output appears on the right](../images/screen-build.png)

Enter `acme/site:1` in "Image Tags" and press "Build", and the build output scrolls in the right-hand field. If you leave "Load" enabled, the built image goes into the host's Docker. If you enable "Push", it is pushed to a registered registry.

In the CLI, you pass the directory of the build materials (the build context) as a path as seen from Arcane's container, not as a host path.

```console
$ arcane-cli images build site --agent 0 -t acme/site:1 --load 2>&1 | tail -n 3

  Error
  build error: build context not found: stat site: no such file or directory
$ arcane-cli images build /builds/site --agent 0 -t acme/site:1 --load 2>&1 | tail -n 3
#6 DONE 0.1s

  ✓ Image built successfully
$ docker images --format '{{.Repository}}:{{.Tag}}' | grep acme
acme/site:1
localhost:5000/acme/web:<none>
```

The first `site` failed because there is no path named `site` in Arcane's container. The second one went through.

The build record is shown in the "Build History" tab on screen. The number of days it is kept is set by `buildHistoryRetentionDays` in Settings (default: 30; confirmed in the source). To hand builds to the Depot service, set `depotProjectId` and `depotToken`. This was not run here.

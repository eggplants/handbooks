# Adopt an existing Compose directory

You have a stack that you ran with `docker compose up -d` in a directory such as `~/stacks/blog` on the host, from before you installed Arcane. You do not need to restart it to bring it under Arcane. When you put the directory in the projects directory, Arcane finds it and starts treating it as a project. What was tested here is a stack started inside the projects directory. Moving one over from `~/stacks/blog` was not tested.

## Put a directory in place and check

The projects directory is the directory set in `ARCANE_PROJECTS_DIRECTORY` in [Installing Arcane](../intro/install.md). Put a directory that contains a Compose file under it. Here, create `legacy2` and start it with `docker compose`, without going through Arcane.

```console
$ mkdir ~/arcane/projects/legacy2
$ cd ~/arcane/projects/legacy2
$ printf 'services:\n  cache:\n    image: redis:alpine\n' > compose.yaml
$ docker compose up -d
 Container legacy2-cache-1 Creating
 Container legacy2-cache-1 Created
 Container legacy2-cache-1 Starting
 Container legacy2-cache-1 Started
```

After a few seconds, open the Projects screen, and `legacy2` has been added to the list with the status "Running". Nothing was done in Arcane.

![legacy2, started without Arcane, appears in the list as a Running project](../images/screen-projects-existing.png)

Arcane watches the projects directory and adds a new directory to the list within a few seconds. It decides the status from the Compose label on the containers (`com.docker.compose.project`). It does not recreate the containers, so the running services do not stop.

## Conditions for being found as a project

Arcane treats a directory as a project when it meets these conditions.

- It has a Compose file with one of these names: `compose.yaml`, `compose.yml`, `docker-compose.yaml`, `docker-compose.yml`, `podman-compose.yaml`, `podman-compose.yml`
- It is within 3 levels of depth, counted from the projects directory. `team/app` and `a/b/c` were found, and `a/b/c/d` was not. You can change this depth with the `projectScanMaxDepth` setting (default: `3`; its name in the interface was not checked)
- A directory that is a symbolic link is not found by default. To handle one, enable the `followProjectSymlinks` setting (not tested)

The project name is the directory name. Whether a name that contains uppercase letters is lowercased was not checked. If directories with the same name exist in different places, such as `team/app` and `other/app`, the name alone cannot tell them apart. In that case, specify the project's ID, for example in the CLI.

## When you delete a directory

If you delete the directory from disk, Arcane removes the project from the list. The running containers do not stop, though.

```console
$ cd ~
$ rm -rf ~/arcane/projects/legacy2
$ docker ps --format '{{.Names}}'
legacy2-cache-1
shop-web-1
shop-cache-1
hook
s3
arcane
dex
wiki-web-1
gitea
registry
```

When many directories disappear at once, the behavior is different. If a single scan would remove two or more projects of the same projects directory, and more than half of the candidates, Arcane removes none of them and writes a warning to the log (confirmed in the source; what was tested is deleting all three). This is a safeguard against the project list becoming empty by accident when you forget to mount the projects volume or get the path mapping wrong. When the directories of three projects were deleted at the same time, all three stayed in the list, and the following warning appeared.

```text
skipping project cleanup: this reconcile would delete most projects in a single pass, which usually means the projects directory is empty, unmounted, or mis-mapped; preserving DB records
```

For a project whose directory was deleted first, trying to remove it with "Destroy" on screen fails because the files cannot be deleted. In that case, `arcane-cli projects destroy <name> --remove-files=false` in the CLI should delete only Arcane's record, but this was not tested.

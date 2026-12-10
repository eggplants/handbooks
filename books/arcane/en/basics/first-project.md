# Run your first project

This chapter replaces the work of connecting to a host over SSH and typing `docker compose up -d` with operations on screen. Arcane calls a set of containers defined in one `compose.yaml` a "project", and you create, start, stop, and delete it from the browser. The project here is a small one that runs a single nginx, and you try it from creation to deletion.

## Create a project

Open Projects in the sidebar. Before you create a project, the list is empty.

![The Projects screen with no projects yet](../images/screen-projects-empty.png)

Press "Create Project" at the upper right, and the screen changes to the editor. `compose.yaml` already contains an example that runs a single nginx. In the name field to the right of "docker01 /" in the breadcrumb, enter `web`. While there is no name yet, the field shows `My New Project` in faint text.

![The new project screen with web entered in the name field](../images/screen-project-new.png)

The example names the container `nginx_service` and the volume `nginx_data`, and writes the port mapping as `"${NGINX_HOST_PORT:-8080}:80"`. This means the host's port `8080` is used unless you set the environment variable `NGINX_HOST_PORT`. [Environment variables and variable files](../projects/variables.md) explains how to pass variables.

Press "Create Project" at the upper right of the editor, and the project's detail screen appears. At this point the file is only saved, and no container is running yet. The status is "Stopped".

![The web screen right after creation. The status is Stopped, and there is an Up button](../images/screen-project-created.png)

Use letters, digits, `-`, and `_` in a name. Other characters are replaced with `_`, and uppercase letters become lowercase. For example, if you enter `My Web App`, the project's name becomes `my_web_app` and the directory that holds its files becomes `My_Web_App`. The name is used as the Compose project name as it is, so it also prefixes the names of containers and volumes.

## Start it with "Up"

Press "Up" at the upper right. It is the same operation as `docker compose up -d`: it pulls the image if it is missing, then creates and starts the containers. When it finishes, the status changes to "Running". The "Services" tab shows the service name (`nginx`) and the port written in `compose.yaml` (`8080` to `80/tcp`).

![The Services tab of the started web project. The status is Running](../images/screen-project-running.png)

Check it on the host.

```console
$ docker ps --filter label=com.docker.compose.project=web --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'
NAMES           IMAGE          STATUS         PORTS
nginx_service   nginx:alpine   Up 6 seconds   0.0.0.0:8080->80/tcp, [::]:8080->80/tcp
$ curl -sI localhost:8080 | head -n 1
HTTP/1.1 200 OK
```

What Arcane started is an ordinary Docker Compose project. The host's `docker compose` command can see it too.

```console
$ docker compose ls --filter name=web
NAME                STATUS              CONFIG FILES
web                 running(1)          /home/alice/arcane/projects/web/compose.yaml
```

If you operate with the host's `docker compose`, it acts on the same containers you started from the screen, because Arcane finds the state from the Compose labels on the containers.

## Where project files live

The files of the project you created are placed in a per-project directory under the directory set in `ARCANE_PROJECTS_DIRECTORY`.

```console
$ ls -l ~/arcane/projects/web
total 4
-rw-r--r--    1 alice    alice          250 Dec 10 01:27 compose.yaml
```

The files are owned by the user set in `PUID`. You can edit them in the editor on screen or in an editor on the host. [Edit files and apply the changes](../projects/edit.md) explains how to edit.

## Stop and delete

Press "Down" on the detail screen to stop and remove the containers. It is the same operation as `docker compose down`. Volumes are not deleted.

```console
$ docker ps -a --filter label=com.docker.compose.project=web --format '{{.Names}}'
$ docker volume ls --filter name=web_nginx --format '{{.Name}}'
web_nginx_data
```

The containers are gone, but the volume `web_nginx_data` remains. Press "Up" and you can recreate the containers with the same volume.

To delete the whole project, use "Destroy" in the "Actions" menu. The confirmation dialog has a checkbox, "Remove volumes (Warning: Data will be lost)". It is unchecked by default. If you press "Destroy" without checking it, the containers and the project files are deleted, and the volume remains.

```console
$ ls ~/arcane/projects/web
ls: /home/alice/arcane/projects/web: No such file or directory
$ docker volume ls --filter name=web_nginx --format '{{.Name}}'
web_nginx_data
```

If you want to discard the contents of the volume, check the box. With the box checked, the contents of the volume are deleted too and cannot be restored. The project files are deleted whether or not the box is checked.

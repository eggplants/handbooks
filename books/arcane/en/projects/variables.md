# Environment variables and variable files

The `compose.yaml` of the first project had the line `"${NGINX_HOST_PORT:-8080}:80"`. It means "use `8080` unless `NGINX_HOST_PORT` is set." Start from the state where you have recreated the first project, `web` (container name `nginx_service`). You want to change this value without rewriting the file. Arcane has two places to put a value: the `.env` of each project, and "global variables" shared by all projects.

## Set values in the project's `.env`

If you put a `.env` in the project's directory, Compose's standard mechanism fills in the `${...}` in `compose.yaml`. On screen too, the "Configuration" tab of the project lists `.env` among the files, and you can edit it there.

```console
$ docker port nginx_service
80/tcp -> 0.0.0.0:8080
80/tcp -> [::]:8080
$ cd ~/arcane/projects/web
$ printf 'NGINX_HOST_PORT=8090\n' > .env
$ ls -a
.
..
.env
compose.yaml
$ docker port nginx_service
80/tcp -> 0.0.0.0:8090
80/tcp -> [::]:8090
```

After creating `.env`, press "Redeploy" on screen and then check the port with `docker port`. Just putting a `.env` in place does not change a running container. When "Redeploy" was pressed, only the service whose value changed was recreated, and the port became `8090`.

## Set values with global variables

When several projects use the same value, set it in Variables, which is under Projects in the sidebar. The "Create Variable" sheet asks for the following items.

| Item | Description |
|---|---|
| Key, Value | The variable's name and value. In the "Paste .env" tab you can register several variables at once |
| Secret | If enabled, the value is stored encrypted and is not shown on screen after saving |
| Inject into all containers | If enabled, the variable is added to the environment variables of all containers. If disabled, it is used only to fill in `${...}` in Compose files |
| Scope | "All Agents" also applies to hosts you add later. "Specific Agents" applies only to the hosts you select |

![The sheet for creating a variable. Enter a key and a value, and choose Secret, injection, and Scope](../images/screen-variable-create.png)

Register `NGINX_HOST_PORT` as a global variable with the value `8085`. The injection switch was left off. In the example below, the project's `.env` was deleted before the variable was registered, and "Redeploy" was pressed after that.

```console
$ docker port nginx_service
80/tcp -> 0.0.0.0:8085
80/tcp -> [::]:8085
```

With no `.env` in the project, the global variable's `8085` was used. Global variables are written out to a file named `.env.global` in the projects directory. The `arcane:noinject` comment marks that this variable is not injected into containers.

```console
$ cat ~/arcane/projects/.env.global
# Global Environment Variables
# These variables are available to all projects
# arcane:noinject NGINX_HOST_PORT

NGINX_HOST_PORT=8085
```

## Which value is used

When the same name has values in several places, the one closest to the project wins. With the global variable still at `8085`, if you also set `8090` in the project's `.env`, the port becomes `8090`.

```console
$ printf 'NGINX_HOST_PORT=8090\n' > ~/arcane/projects/web/.env
$ docker port nginx_service
80/tcp -> 0.0.0.0:8090
80/tcp -> [::]:8090
```

![The value that goes into ${NGINX_HOST_PORT:-8080} in compose.yaml is the first one found when looking in the project's .env, then the global variables, then the default in compose.yaml](../images/variables-precedence.svg)

## When you pass values to a container's environment

`.env` and global variables only fill in the `${...}` in `compose.yaml`. They do not become environment variables inside the container.

```console
$ docker exec nginx_service env | grep NGINX_HOST_PORT; true
```

It prints nothing. To make a value an environment variable of the container, the usual Compose way is to write it in `environment` or `env_file` in `compose.yaml`. Arcane also has two methods of its own.

- Enable "Inject into all containers" on a global variable
- Enable "Auto Inject Env Variables" (`autoInjectEnv`) in Settings. The variables in the project's `.env` are then passed to all containers of that project

Try the first one. Enable "Inject into all containers" on the registered `NGINX_HOST_PORT` and redeploy (the same operation as the switch on screen was done with `variables update --inject` in the CLI).

```console
$ docker exec nginx_service env | grep NGINX_HOST_PORT
NGINX_HOST_PORT=8085
```

For the second, write `GREETING=hello` in the project's `.env`, enable `autoInjectEnv` in Settings, and redeploy.

```console
$ docker exec nginx_service env | grep GREETING
GREETING=hello
```

In the example that injected the global variable, the project's `.env` has `8090`, yet the container's environment received the global variable's `8085`. The port substitution still used `8090`, as in the previous section. The `${...}` substitution used the project's `.env`, and the container's environment used the global variable. If you set the same name in both places, the results disagree, so avoid doing that.

An injected variable becomes visible to the processes inside the container. If you pass a secret value such as a password to all containers, unrelated containers can see it too. Use injection only where it is needed.

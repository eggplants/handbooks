# Users and permissions

You want to show your colleague bob only the container list and the logs. You do not want to give out the administrator's password, and you do not want bob to stop a production container by accident. Arcane assigns roles to users and allows only the permissions that a role has. A role assignment can apply to the whole manager or to just one agent.

![A user gets roles through assignments, and an OIDC user gets them through group mappings. A role is a bundle of permissions, and an operation without the needed permission gets a 403. An API key chooses permissions directly, without going through a role](../images/access-model.svg)

## Built-in roles

There are six roles from the start. The descriptions are the same as those on screen.

| Role | ID | Description |
|---|---|---|
| Admin | `role_admin` | Full administrative access |
| Deployer | `role_deployer` | Deploy and lifecycle containers and projects |
| Editor | `role_editor` | Read and write on Docker resources |
| Monitor | `role_monitor` | Observability-only access: logs, dashboards, events |
| No-Shell Editor | `role_no_shell_editor` | Editor without interactive container shell access |
| Viewer | `role_viewer` | Read-only access to all resources |

In the CLI, you use these IDs when you assign roles. On screen, you can list them under "Roles" in System. In the CLI output below, PERMISSIONS at the right end is the number of permissions the role has.

![The list of roles. The six built-in ones and the custom role logs-reader, created later, are listed. The number at the right end is the number of permissions](../images/screen-roles.png)

```console
$ arcane-cli admin roles list

┌──────────────────────┬─────────────────┬──────────┬───────┬─────────────┐
│ ID                   │ NAME            │ TYPE     │ USERS │ PERMISSIONS │
├──────────────────────┼─────────────────┼──────────┼───────┼─────────────┤
│ role_admin           │ Admin           │ built-in │ 1     │ 236         │
│ role_deployer        │ Deployer        │ built-in │ 0     │ 72          │
│ role_editor          │ Editor          │ built-in │ 0     │ 188         │
│ role_monitor         │ Monitor         │ built-in │ 0     │ 41          │
│ role_no_shell_editor │ No-Shell Editor │ built-in │ 0     │ 187         │
│ role_viewer          │ Viewer          │ built-in │ 0     │ 66          │
└──────────────────────┴─────────────────┴──────────┴───────┴─────────────┘

  Showing: 6/6 roles
```

## Create a user

Press "Create User" under "Users" in System, or create one with the API. `arcane-cli admin users create` was refused with a 422 in 3.2.1. The CLI sends an empty `timeFormat`, and the server requires one of `auto`, `12h`, and `24h`.

```console
$ arcane-cli admin users create --username bob --email bob@example.com --display-name Bob --password 'Bob-passw0rd-2026!' 2>&1 | grep -o '"location":"[^"]*"'
"location":"body.timeFormat"
```

Send the API request with `timeFormat`. Pass an administrator's API key in the `X-API-Key` header. In this book's environment, an administrator's API key created beforehand is saved in `~/arcane-key`. Save the following JSON to `~/bob.json` and send it.

```json
{"username": "bob", "email": "bob@example.com", "displayName": "Bob", "password": "Bob-passw0rd-2026!", "timeFormat": "auto"}
```

```console
$ curl -s -X POST localhost:3552/api/users -H "X-API-Key: $(cat ~/arcane-key)" -H 'Content-Type: application/json' -d @bob.json | jq -c '{success, username: .data.username, roles: .data.roleAssignments}'
{"success":true,"username":"bob","roles":[]}
```

bob, just created, cannot do anything. If you log in as bob and try to get the container list, you are refused for lack of permission. Log in by sending the user name and password to `/api/auth/login`. Attach the cookie that comes back to the following calls.

```console
$ curl -s -c bob.jar -X POST localhost:3552/api/auth/login -H 'Content-Type: application/json' -d @bob-login.json | jq -c '{success}'
{"success":true}
$ curl -s -b bob.jar localhost:3552/api/agents/0/containers | jq -r .detail
permission denied: containers:list
```

`containers:list` in `permission denied: containers:list` is the name of the missing permission. A permission name has the form `resource:action`. An operation without the needed permission is refused with HTTP 403 (confirmed in the source; the output above shows only the response's `detail`).

## Assign a role

`admin roles assign` assigns a role to a user. This command replaces the user's manual assignments with the ones you specify. It does not add to them.

```console
$ arcane-cli admin roles assign $(arcane-cli admin users list --json | jq -r '(.data // .)[] | select(.username=="bob") | .id') --role role_viewer

  ✓ User edd7a79f-edc4-4530-b795-a114dc33f36f now has 1 role assignment(s)
$ curl -s -b bob.jar -o /dev/null -w '%{http_code}\n' localhost:3552/api/agents/0/containers
200
$ curl -s -b bob.jar -X POST 'localhost:3552/api/agents/0/containers/web?action=stop' | jq -r .detail
permission denied: containers:stop
```

Viewer can get the list, but cannot stop anything. After the assignment was changed, bob did not have to log in again. With the same cookie, the result changed from the next call.

## Create your own role

Viewer can read most resources. What you want to show bob is only the container list and the logs. Create a role that has only the permissions you need.

```console
$ arcane-cli admin roles create --name logs-reader -d 'Read container logs' -p containers:list -p containers:read -p containers:logs

  ✓ Role logs-reader created
  ID                 0e00500d-e535-4325-b7c4-72d04ac7b5b8
  Permissions        3
```

You can list the permission names with `arcane-cli admin roles permissions`. On screen, "Create Role" shows the same list as checkboxes. Some resources, such as `containers`, can be assigned "per agent", and others, such as `users`, can be assigned only "globally".

![The screen for creating a role. Enter a name and a description, and choose permissions from the list on the right. Each resource has a tag of "Global" or "Per-agent"](../images/screen-role-new.png)

Assign the role you created to bob.

```console
$ arcane-cli admin roles assign $(arcane-cli admin users list --json | jq -r '(.data // .)[] | select(.username=="bob") | .id') --role $(arcane-cli admin roles list --json | jq -r '(.data // .)[] | select(.name=="logs-reader") | .id')

  ✓ User edd7a79f-edc4-4530-b795-a114dc33f36f now has 1 role assignment(s)
$ curl -s -b bob.jar -o /dev/null -w '%{http_code}\n' localhost:3552/api/agents/0/containers
200
$ curl -s -b bob.jar localhost:3552/api/agents/0/projects | jq -r .detail
permission denied: projects:list
```

The container list can be fetched, but the project list is refused.

You can change the permissions of a role you created with `admin roles update`. You cannot change or delete a built-in role. These two points were confirmed in the source. They were not run.

## Assign for specific agents only

You can limit a role assignment to an agent with `--role <role ID>:<agent ID>`. Let bob operate only the containers on docker02.

```console
$ arcane-cli admin roles assign $(arcane-cli admin users list --json | jq -r '(.data // .)[] | select(.username=="bob") | .id') --role role_deployer:$(arcane-cli agents list --json | jq -r '(.data // .)[] | select(.name=="docker02") | .id')

  ✓ User edd7a79f-edc4-4530-b795-a114dc33f36f now has 1 role assignment(s)
$ arcane-cli admin roles assignments $(arcane-cli admin users list --json | jq -r '(.data // .)[] | select(.username=="bob") | .id')

┌───────────────┬──────────────────────────────────────┬────────┬──────────────────┐
│ ROLE          │ SCOPE                                │ SOURCE │ CREATED          │
├───────────────┼──────────────────────────────────────┼────────┼──────────────────┤
│ role_deployer │ 955bd902-65f3-4ec5-b656-42a7f790e624 │ manual │ 2026-12-10 01:44 │
└───────────────┴──────────────────────────────────────┴────────┴──────────────────┘
```

The "SCOPE" column shows docker02's agent ID, not `global`. To check, an nginx container, `d2web`, was created on docker02. The containers on docker02 can be stopped and started again. The containers on docker01 cannot be stopped.

```console
$ E=$(arcane-cli agents list --json | jq -r '(.data // .)[] | select(.name=="docker02") | .id'); curl -s -b bob.jar -o /dev/null -w 'docker02 stop: %{http_code}\n' -X POST "localhost:3552/api/agents/$E/containers/d2web?action=stop"; curl -s -b bob.jar -o /dev/null -w 'docker02 start: %{http_code}\n' -X POST "localhost:3552/api/agents/$E/containers/d2web?action=start"
docker02 stop: 200
docker02 start: 200
$ curl -s -b bob.jar -X POST 'localhost:3552/api/agents/0/containers/web?action=stop' | jq -r .detail
permission denied: containers:stop
```

The type definition also has a form that limits a role assignment to one specific resource, such as a project or a container (`resourceType` and `resourceId`). That the CLI's `--role` does not accept this form was confirmed in the source. An assignment limited to a resource was not tested.

## The list of users

The "Users" screen shows the roles assigned to each user. A user with no role is shown as "No access". Users who came in through an external login are covered in [Single sign-on with OIDC](oidc.md). The next screenshot was taken when the custom role had been assigned.

![The list of users. arcane has Admin, bob has logs-reader, and kilgore, who came in through OIDC, has no role and shows "No access"](../images/screen-users.png)

In "Groups", you can put users into groups and assign roles to the groups. This was not tested.

The password requirements are set in "General" under "Authentication" in System. By default, a password needs at least 12 characters and one each of an uppercase letter, a lowercase letter, a digit, and a symbol. The time until a login expires (Session Timeout) is also set on the same screen. The default is 1440 minutes, and the range you can set is 15 to 525600 minutes.

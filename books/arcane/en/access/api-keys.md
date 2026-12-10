# Automate with API keys

You want to allow a CI job to redeploy only the project `ci-demo`. If you give the job an administrator's password, a leak hands over everything in Arcane. With an API key, you can give it only the permissions it needs, and you can also set an expiry date.

## Create a key with narrowed permissions

On screen, create one under "API Keys" in System. You decide the name and description, the expiry date, and the permissions. You choose the permissions from the same list as when you create a role. You cannot narrow permissions down to one project. You can narrow them only down to an agent (covered in a later section).

![The sheet for creating an API key. Decide the name, description, and expiry date (Expires), and choose only the permissions you need from the list](../images/screen-apikey-new.png)

The sheet says "Choose the permissions this key may use. You cannot grant a permission you do not hold yourself." This restriction was not tested.

In the CLI, pass the permissions to `admin api-keys create` by repeating `-p`. Write the expiry date in RFC 3339 form in `--expires-at`. The key is shown only once, when it is created. For this book, the key is shortened to its beginning. The key in the output was saved to `~/ci-deploy.key`.

```console
$ arcane-cli admin api-keys create ci-deploy -d 'Redeploy ci-demo from CI' -p projects:list -p projects:read -p projects:deploy --expires-at 2027-12-31T00:00:00Z | tee ci-deploy.out

  ✓ API key created successfully

  API Key Details
  ID                 39a25b3e-1d4f-47a6-ada2-dcc46a7358f9
  Name               ci-deploy
  Key                arc_cec2…
  Created            2026-12-10 00:22

  Store the token securely - it will not be shown again!
```

## Call with the key

Put the API key in the `X-API-Key` header. You need neither a login nor a cookie.

```console
$ P=$(arcane-cli projects list --agent 0 --json | jq -r '(.data // .)[] | select(.name=="ci-demo") | .id'); curl -s -o /dev/null -w '%{http_code}\n' -X POST -H "X-API-Key: $(cat ~/ci-deploy.key)" "localhost:3552/api/agents/0/projects/$P/deploy?action=redeploy"
200
```

The redeploy call went through. An operation that was not allowed is refused (HTTP 403; confirmed in the source). The user list needs `users:list`.

```console
$ curl -s -H "X-API-Key: $(cat ~/ci-deploy.key)" localhost:3552/api/users | jq -r .detail
permission denied: users:list
```

As with roles, the name of the missing permission follows `permission denied`.

## A key narrowed to an agent

If you write `<permission>@<agent ID>`, you can attach that permission to only one agent. A permission without `@` applies to all agents.

```console
$ E=$(arcane-cli agents list --json | jq -r '(.data // .)[] | select(.name=="docker02") | .id'); arcane-cli admin api-keys create ci-env -p projects:list@$E -p containers:list@$E | tee ci-env.out

  ✓ API key created successfully

  API Key Details
  ID                 315d59f1-d5b1-4cae-a02c-7e43529a8027
  Name               ci-env
  Key                arc_af04…
  Created            2026-12-10 00:22

  Store the token securely - it will not be shown again!
```

The container list of docker02 can be fetched, and the container list of docker01 is refused.

```console
$ E=$(arcane-cli agents list --json | jq -r '(.data // .)[] | select(.name=="docker02") | .id'); curl -s -o /dev/null -w 'docker02: %{http_code}\n' -H "X-API-Key: $(cat ~/ci-env.key)" "localhost:3552/api/agents/$E/containers"
docker02: 200
$ curl -s -H "X-API-Key: $(cat ~/ci-env.key)" localhost:3552/api/agents/0/containers | jq -r .detail
permission denied: containers:list
```

## List and revoke keys

You can see the list of keys with `admin api-keys list`. If you delete a key, calls with that key are refused immediately (HTTP 401; confirmed in the source).

```console
$ arcane-cli admin api-keys list --json | jq -r '(.data // .)[] | select(.name | startswith("ci-")) | .name'
ci-env
ci-deploy
$ arcane-cli admin api-keys delete $(arcane-cli admin api-keys list --json | jq -r '(.data // .)[] | select(.name=="ci-deploy") | .id') --yes

  ✓ API key deleted successfully
$ curl -s -H "X-API-Key: $(cat ~/ci-deploy.key)" localhost:3552/api/agents/0/projects | jq -r .detail
Unauthorized: invalid API key
```

That a key past its expiry date stops working was not tested.

## A fixed key tied to the administrator

Sometimes you want to decide the key for CI and the like from the first time Arcane starts. If you pass a value to `ARCANE_ADMIN_STATIC_API_KEY`, it is registered as the first administrator's key at every startup. You can create the value with `arcane-cli generate apikey`. This command only creates a value locally and sends nothing to the server (confirmed in the source).

```console
$ arcane-cli generate apikey | sed -E 's/(arc_.{4}).*/\1…/'
arc_6066…
```

If you remove the environment variable and start again, the registered key disappears (confirmed in the source). A fixed key has all of the administrator's permissions, so do not use it for a key whose permissions you want to narrow.

## The logged-in user's own keys

`arcane-cli auth api-keys` handles the logged-in user's own keys. There are also "Federated Credentials", which exchange a short-lived token issued by an external OIDC provider for an Arcane token from CI (`arcane-cli admin federated create`, `arcane-cli auth federated`). Neither was tested.

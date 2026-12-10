# Call the API directly

You want to use an operation the CLI does not have, or run Arcane from a place where you cannot install `arcane-cli` (such as a CI container). Arcane's screen and CLI both do everything through the HTTP API. You can call the same API directly with `curl`.

## Three ways to authenticate

The API authenticates with one of the following.

| Method | How to use it | Suited to |
|---|---|---|
| API key | The `X-API-Key: arc_…` header | Scripts and CI. You can narrow the permissions ([Automate with API keys](../access/api-keys.md)) |
| Bearer token | The `Authorization: Bearer <JWT>` header. `POST /api/auth/login` returns it as `data.token` | Scripts used only for a short time |
| Cookie | The cookie that `POST /api/auth/login` returns | Browsers. The screen uses this |

To log in, send the user name and password.

```console
$ curl -s -X POST localhost:3552/api/auth/login -H 'Content-Type: application/json' -d '{"username":"arcane","password":"Arcane-alice-2026"}' | jq -c '{success, keys: (.data | keys)}'
{"success":true,"keys":["expiresAt","refreshToken","status","success","token","user"]}
```

You can fetch the OpenAPI definition at `/api/openapi.json`. It is disabled on agents, and only the manager returns it (confirmed in the source).

```console
$ curl -s localhost:3552/api/openapi.json | jq -c '{title: .info.title, version: .info.version, paths: (.paths | length)}'
{"title":"Arcane API","version":"3.2.1","paths":352}
```

## Agent IDs and paths

The paths of the API that handles resources have the form `/api/agents/<agent ID>/…`. The manager's host has the ID `0`. The container list is `/api/agents/0/containers`, and for docker02 it is `/api/agents/<docker02's ID>/containers`. Things that do not depend on an agent, such as users, roles, and the authentication settings, do not have `agents` in the path, as in `/api/users` and `/api/roles`.

An operation is expressed by the HTTP method and the `action` query. You write a container in the path by its name or ID. Prepare a container named `api-demo`, stop it, and start it again.

```console
$ curl -s -o /dev/null -w '%{http_code}\n' -X POST -H "X-API-Key: $(cat ~/arcane-key)" 'localhost:3552/api/agents/0/containers/api-demo?action=stop'
200
$ docker ps -a --filter name=api-demo --format '{{.Names}}: {{.Status}}'
api-demo: Exited (0) Less than a second ago
$ curl -s -o /dev/null -w '%{http_code}\n' -X POST -H "X-API-Key: $(cat ~/arcane-key)" 'localhost:3552/api/agents/0/containers/api-demo?action=start'
200
$ docker ps -a --filter name=api-demo --format '{{.Names}}: {{.Status}}'
api-demo: Up Less than a second
```

## The shape of responses

A successful response has `success` and `data`. A list also has `pagination`. The number of items returned at a time is set by `limit`, and the position to start reading from is set by `start`.

```console
$ curl -s -H "X-API-Key: $(cat ~/arcane-key)" 'localhost:3552/api/agents/0/containers?limit=2&start=0' | jq -c '{success, n: (.data | length), pagination}'
{"success":true,"n":2,"pagination":{"totalPages":5,"totalItems":10,"currentPage":1,"itemsPerPage":2,"grandTotalItems":10,"hasNextPage":true}}
```

The shape of a failed response differs by endpoint. For those that return JSON with `title`, `status`, and `detail`, the reason is in `detail` (`permission denied: containers:stop`, shown when a permission is missing, is this form. The example is in [Users and permissions](../access/README.md)). A path that does not exist and the like return `{"success": false, "error": "…"}`.

```console
$ curl -s -H "X-API-Key: $(cat ~/arcane-key)" localhost:3552/api/nothing-here
{"success":false,"error":"API endpoint not found: /api/nothing-here"}
```

## Rate limits

Authentication-related paths such as login have a limit on the number of requests per minute for each source IP address. The main paths confirmed in the source are as follows. `/api/auth/login`, the password change, the passkey login, and `/api/oidc/callback` allow 5 per minute (the burst, meaning the upper limit accepted in a row, is also 5), and the token refresh and the OIDC device authorization allow 30 per minute. When you exceed the limit, 429 is returned.

```console
$ for i in 1 2 3 4 5 6 7; do curl -s -o /dev/null -w '%{http_code} ' -X POST localhost:3552/api/auth/login -H 'Content-Type: application/json' -d '{"username":"arcane","password":"wrong"}'; done; echo
401 401 401 401 401 429 429
```

If you run Arcane behind a reverse proxy, every client appears to come from the proxy's single IP address. In that case, this limit is shared by everyone ([Put Arcane behind a reverse proxy](../ops/README.md)).

## Call it with a webhook, without a login or an API key

There is also a way to call just one operation from CI without a login or an API key. That is a webhook ([Trigger Arcane from outside with webhooks](../notify/webhooks.md)).

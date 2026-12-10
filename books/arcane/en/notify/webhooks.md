# Trigger Arcane from outside with webhooks

When CI finishes pushing a new image, you want to update `web` in production. You do not want to hand Arcane's login credentials to CI for that. An Arcane webhook lets you call one specific operation, and only that, with a single URL. The token in the URL is the key that permits the operation. The "Generic Webhook" in the previous chapter is one that Arcane sends out ([Receive notifications](README.md)), so it points in the opposite direction from the webhook in this chapter.

![When CI or similar POSTs to a URL containing a token, Arcane runs only the one operation tied to that token](../images/webhook-trigger.svg)

## Create a webhook

Under "Webhooks" in "System" in the sidebar, press "Create Webhook". Choose the name, the agent, the kind of target, the target, and the action. In the CLI, it is `arcane-cli webhooks create`.

![The list of webhooks. deploy-web is tied to the update of the container web](../images/screen-webhooks.png)

The source decides the actions (`--action`) you can choose for each kind of target (`--target`) as follows. Whether a combination that is not listed here is refused at creation was not tested.

| Kind of target | Target (`--target-id`) | Actions |
|---|---|---|
| `container` | The container's name or ID | `update`, `start`, `stop`, `restart`, `redeploy` |
| `project` | The project's ID | `update`, `up`, `down`, `restart`, `redeploy` |
| `updater` | None | `run` |
| `gitops` | The Git sync's ID | `sync` |

Create a webhook that updates a container. The token is shown only once, right after it is created, so save it to a file.

```console
$ arcane-cli webhooks create --name deploy-web --target container --target-id web --action update --agent 0 --json | jq -r '(.data // .) | .token' | tee ~/webhook-token | cut -c1-24
arc_wh_a11058600c07e1e46
```

The long string that starts with `arc_wh_` is the token (the output shows only the first 24 characters). The list shows only the first few characters (the prefix) (confirmed on screen).

## Call the URL

Append the token to the URL and call it with POST. No login is needed. The token is the only key.

```console
$ curl -s localhost:8400 | grep -o '<title>.*</title>'
<title>Welcome to nginx!</title>
$ curl -s -w '\n%{http_code}\n' -X POST localhost:3552/api/webhooks/trigger/$(cat ~/webhook-token)
{"success":true,"data":{"status":"accepted"}}
202
$ curl -s localhost:8400
v2
```

The response was 202, and `status` in the body was `accepted`. When checked afterward, the page of `web` had changed to the content of the new image (`v2`). All that 202 means is that the request was accepted. The operation runs in the background, and the result is recorded in the activity ([Find out what happened](../events/README.md)). The caller cannot tell from the response whether the update succeeded.

With a wrong token, a 404 is returned.

```console
$ curl -s -w '\n%{http_code}\n' -X POST localhost:3552/api/webhooks/trigger/arc_wh_nope
{"success":false,"error":"invalid webhook token"}
404
```

From the CLI, `arcane-cli webhooks trigger` makes the same call (not tested).

## Check the result

Even when a call is accepted, the operation can fail. For example, if you create a project webhook with the project's name, the creation succeeds and the call is accepted with `accepted`. The background operation, however, fails.

```console
$ arcane-cli webhooks create --name restart-shop-by-name --target project --target-id shop --action restart --agent 0 --json | jq -r '(.data // .) | .token' > ~/shop-token
$ curl -s -X POST localhost:3552/api/webhooks/trigger/$(cat ~/shop-token)
{"success":true,"data":{"status":"accepted"}}
$ arcane-cli activities list --agent 0 --type project_restart -n 1 --json | jq -r '.data[0] | [.type, .status, .latestMessage] | @tsv'
project_restart	failed	project not found
```

The activity recorded a failure with `project not found`. For a project webhook, pass the project's ID, not its name. You can find the ID in the ID column of `arcane-cli projects list`.

```console
$ arcane-cli webhooks create --name restart-shop --target project --target-id $(arcane-cli projects list --agent 0 --json | jq -r '(.data // .)[] | select(.name=="shop") | .id') --action restart --agent 0 --json | jq -r '(.data // .) | .token' > ~/shop-token
$ curl -s -X POST localhost:3552/api/webhooks/trigger/$(cat ~/shop-token)
{"success":true,"data":{"status":"accepted"}}
$ arcane-cli activities list --agent 0 --type project_restart -n 1 --json | jq -r '.data[0] | [.type, .status, .latestMessage] | @tsv'
project_restart	success	Project restarted
```

When you build a webhook into CI, try one real call first and check that the activity becomes `success`.

## Handle the token

Anyone who knows the token can call that operation. Treat it like a password, put it in CI's secrets, and keep it out of logs. The list shows only the prefix, and there is no way to see the token itself afterward.

If it may have leaked, delete the webhook and create it again. If you only want to stop it, you can disable it with `--enabled=false` of `webhooks update` (not tested).

```console
$ arcane-cli webhooks delete $(arcane-cli webhooks list --agent 0 --json | jq -r '.data[] | select(.name=="deploy-web") | .id') --agent 0 --yes

  ✓ Webhook 7b1f799d-3708-4875-addd-1ef5d0cfb8a9 deleted successfully
$ curl -s -w '\n%{http_code}\n' -X POST localhost:3552/api/webhooks/trigger/$(cat ~/webhook-token)
{"success":false,"error":"webhook not found"}
404
```

A deleted token returns 404. To delete, pass the ID from the list, not the name.

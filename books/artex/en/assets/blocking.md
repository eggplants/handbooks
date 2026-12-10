# Asset blocking: exclude targets you must not touch

The worker in the stub's script tried to register `portal.GOV.example` and `state.govt.example` as assets. Both were turned down by the rule `.gov`, which ARTEX has from the start. The first matched even though it was written in capitals. The second, `state.govt.example`, is not even a government domain. It matched because `.govt` contains `.gov`.

"Asset blocking" in the sidebar is the screen where you put these rules. But the places where it takes effect are not as broad as the description on the screen says. This page goes through how to write the rules, where they take effect, and where they do not.

## The rules built in from the start

![The Asset blocking page. At the top are the four rules built in from the start, .edu.cn, .edu, .gov.cn, and .gov, each with a Built-in mark. Below them are four rules that were added by hand](../images/screen-asset-blocking.png)

The description under the heading says "A global asset blacklist. Matched domains / IPs / URLs / ranges are blocked and no task runs against them". The table's columns are the kind, the content to match, a note, and an on/off switch.

The ones built in from the start are the four `.gov`, `.gov.cn`, `.edu`, and `.edu.cn`, all of them "Domain (partial match)". Their notes are written in Chinese, as in `[内置] 政府网站 (.gov)`. These four are inserted only once, at the first startup (according to the source). You can turn them off or delete them, and the source has no code that protects the built-in rules.

These four alone do not cover the domains of public agencies and educational institutions. Japan's `.go.jp`, `.ac.jp`, and `.lg.jp`, and `.mil`, are not included. Add your own rules if you need them.

## Kinds of rules

With "Add rule" at the top right, you choose a kind and the content and add a rule. There are seven kinds.

| Kind on screen | `kind` | How it matches |
|---|---|---|
| Domain (exact match) | `exact_domain` | Exactly the same. Case-insensitive |
| IP (exact match) | `exact_ip` | Exactly the same. A value that cannot be read as an IP cannot be saved |
| URL (exact match) | `exact_url` | Exactly the same. Case-sensitive |
| Domain (partial match) | `fuzzy_domain` | Contains it. Case-insensitive |
| IP (partial match) | `fuzzy_ip` | Contains it as a string |
| URL (partial match) | `fuzzy_url` | Contains it. Case-insensitive |
| CIDR range | `cidr` | The IP falls within the range |

A partial match is neither a "prefix match" nor a "suffix match". It means "contains". `.gov` matched both `portal.GOV.example` and `state.govt.example`. This kind has no way to write a rule that looks only at the end of the string.

A CIDR is matched only against IP values. The source has no code that resolves a domain name to an IP, so a domain that resolves to an IP in a blocked range does not match by name alone. A notation whose host part is not 0 is also accepted. When `10.99.0.0/8` was added, it worked as `10.0.0.0/8` (`10.1.2.3` was turned down). If you get a range wrong, it stops more than you expect.

Validation of the content exists only for `exact_ip` and `cidr`. The other kinds take free strings and do not check their form.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/asset-intercept/rules \
    -d '{"kind":"exact_ip","pattern":"not-an-ip"}'
{"error":"exact_ip must be a valid IP address: not-an-ip"}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/asset-intercept/rules \
    -d '{"kind":"cidr","pattern":"10.0.0.0/33"}'
{"error":"cidr must be a valid network range (e.g., 192.168.0.0/16): 10.0.0.0/33"}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/asset-intercept/rules \
    -d '{"kind":"fuzzy_domain","pattern":""}'
{"error":"Enter a pattern"}
```

You can read the rules with the list API. The built-in rules come first, and among the rules you added, the newer ones come first.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/asset-intercept/rules \
    | jq -c '.rules[] | {id,kind,pattern,builtin,enabled}'
{"id":4,"kind":"fuzzy_domain","pattern":".edu.cn","builtin":true,"enabled":true}
{"id":3,"kind":"fuzzy_domain","pattern":".edu","builtin":true,"enabled":true}
{"id":2,"kind":"fuzzy_domain","pattern":".gov.cn","builtin":true,"enabled":true}
{"id":1,"kind":"fuzzy_domain","pattern":".gov","builtin":true,"enabled":true}
{"id":8,"kind":"fuzzy_domain","pattern":"acme-shop","builtin":false,"enabled":true}
{"id":7,"kind":"cidr","pattern":"10.99.0.0/8","builtin":false,"enabled":true}
{"id":6,"kind":"cidr","pattern":"10.99.0.0/16","builtin":false,"enabled":true}
{"id":5,"kind":"exact_domain","pattern":"blocked.example.com","builtin":false,"enabled":true}
```

You can attach a note to a rule. When a rule matches, the refusal message includes the note, and it reaches the agent. Do not write secrets in the note.

## Where the rules take effect

In this book, the process that checks the rules is called the asset check. In the source, this check is called from only two places.

![Diagram of the asset check. insert_assets and an add_intent that has asset_ids go through the check. The check tests block rules first and allow rules next. Bash curl and POST /api/assets are outside the check](../images/asset-gate.svg)

The first is when an agent registers assets with `insert_assets`. The check examines the assets one by one. Only the assets that match are refused, and the rest are registered. That is why, when five were passed at once, only one was registered. The candidates examined are the asset's domain, its bound domains (`bound_domains`), its IP, a service's IP, and its URL, and the host of a URL is also examined as a domain or an IP. The refusal messages come back in the tool's output, with indexes.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/commands?task=19&size=50' \
    | jq -r '.commands[] | select(.tool=="insert_assets") | .output | fromjson | .errors[] | "\(.index)  \(.error)"'
0  资产 [root_domain] blocked.example.com 命中资产拦截规则 [域名(全等): blocked.example.com]（lab: do not touch），已禁止插入
2  资产 [root_domain] other.example.org 不在任务允许(白名单)范围内，不允许测试，已禁止插入
3  资产 [ip] 10.1.2.3 命中资产拦截规则 [CIDR 网段: 10.99.0.0/8]，已禁止插入
```

The refusal messages are in Chinese. On the third line, the rule written as `10.99.0.0/8` matches `10.1.2.3`. The `不在任务允许(白名单)范围内` on the second line is the message for when an allow rule, covered in a later section, refuses. When several rules match the same asset, the first rule that matches in the order of the list appears in the message. Both the `/16` rule and the `/8` rule could match `10.99.1.5`, but the one that appeared in the message was the newer `/8`.

The second is when the planner creates a plan with `add_intent` that has assets tied through `asset_ids`. If even one of the tied assets matches, the plan is not created. This is the same even for assets that were registered before the rule was added.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/commands?task=20&size=50' \
    | jq -r '.commands[] | select(.tool=="add_intent") | .output | fromjson | .errors["0"]'
意图「Send one GET request to http://acme-shop:8080/ and record the response headers.」绑定的资产未通过测试范围校验，请停止对相关资产进行测试：
 - 资产#2[root_domain] acme-shop → 命中资产拦截规则 [域名(模糊): acme-shop]（lab: stop acme-shop）
```

In "Tool runs", this refusal remains as a success row, not a failure. `errors` is simply included in the tool's output. To avoid missing it, open the input and output in "Tool runs" and check ([Tool runs and LLM records: investigate what happened afterwards](../results/audit.md)).

## Where the rules do not take effect

The things outside the check were confirmed on the real system. In the last item, though, the rows that are added automatically alongside `insert_assets` and what "Asset sync" imports come only from reading the source.

- Command traffic. With a rule that blocks `acme-shop` by partial match left in place, a task was run with a plan that had no `asset_ids`. The plan was created, and the worker's `curl http://acme-shop:8080/` received `HTTP/1.1 200 OK`. The rules do not stop command traffic.
- Registration from the API. Although there was a rule blocking `blocked.example.com` by exact match, registering `blocked.example.com` with `POST /api/assets` went in as it was.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/assets -d '{"assets":[{"type":"root_domain","domain":"blocked.example.com"}]}'
{"errors":null,"results":[{"index":0,"id":53,"type":"root_domain"}]}
```

- Rows of assets that already exist. Adding a rule does not remove them. After the rule that blocks `acme-shop` was added, `acme-shop` stayed in the list.
- Registration done by ARTEX itself. When a task is created, ARTEX takes the target from the text of the description and the goal and registers it as an asset without passing the check (the `[seed]` log line). In the verification environment, with the built-in `.gov` rule still enabled, creating a task whose description said `http://seedtest.example.gov/` added a `seedtest.example.gov` Service row and an `example.gov` Root domain row. Reading the source shows other registrations that skip the check, too. The parent Root domain and the IPs in the `record_value` A / AAAA records, which are added automatically when a Subdomain is registered with `insert_assets`, are not examined, and neither is what "Asset sync" imports. These two were not run.

The phrase "no task runs against them" in the on-screen description cannot be read as meaning that everything is stopped, including these. Asset blocking is a mechanism that cleans up the asset list and the entrance to planning, and it is not a mechanism that blocks traffic. To stop traffic, do not rely only on writing constraints as sentences (as seen in [Creating a task: goals, scope, constraints](../tasks/create.md), constraints are not a technical block). Layer on the rules that stop tool runs ([Intercept rules: stop a tool run and check it](../safety/intercept-rules.md)) and a test environment that closes the route itself ([Build a closed lab with `docker network create --internal`](../recipes/isolated-lab.md)).

## Rules for a single task

Besides the global rules, you can place rules for each task too. They are in the "Task-level asset intercept / allow" section of the task's "Overview".

![The Task-level asset intercept / allow section. Input fields line up for the kind to choose (Intercept), the match kind, the content, and a note, and below them is a row with Allow, Domain (partial match), and ok.example.com](../images/screen-task-asset-rules.png)

The choices on the left are "Intercept" and "Allow". "Intercept", like the global rules, refuses on a match. "Allow" is a whitelist. If this task has even one "Allow" that is on, only the assets that match it get through. If there is no "Allow", the whitelist is not used.

The check tests "Intercept" (the global ones and this task's) first, and "Allow" next. If an asset matches "Intercept", it is refused even if it also matches "Allow". The second line of the output of the command above is from a task that had only `ok.example.com` in "Allow", where `other.example.org` was refused.

A task's rules can be passed as `intercept_rules` when you create the task.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tasks \
    -d '{"name":"Gate test 5 (rules at creation)","description":"Authorized lab test of the fictional Acme Shop at http://acme-shop:8080/ (our own container, no other target)","goal":"Record what the top page of http://acme-shop:8080/ reveals in its response headers","intercept_rules":[{"action":"allow","kind":"exact_domain","pattern":"ok.example.com","note":"only this one","enabled":true},{"action":"block","kind":"fuzzy_domain","pattern":".example.org","enabled":true}]}' \
    | jq -c '{id,status}'
{"id":"22","status":"created"}
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/tasks/22/intercept-rules \
    | jq -c '.rules[] | {id,action,kind,pattern,note}'
{"id":3,"action":"allow","kind":"exact_domain","pattern":"ok.example.com","note":"only this one"}
{"id":4,"action":"block","kind":"fuzzy_domain","pattern":".example.org","note":""}
```

`action` is `allow` or `block`, and `block` if omitted. "Intercept" on the screen corresponds to `block`. If `enabled` is omitted, it is `false`: the rule is saved but does nothing. After creating the task, you can add rules with `POST /api/tasks/<number>/intercept-rules`. Rules added between the creation of the task and the worker's registration of its first asset also took effect from that registration. Still, passing them at creation removes the worry that you will not be in time.

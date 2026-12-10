# Create a task from the API with `curl` and `jq`

You want to have one target investigated overnight and receive only the list of findings in the morning, without opening the screen. ARTEX's screens all sit on top of the same API, so logging in, creating a task, and getting the results can be done with just `curl` and `jq`.

The flow has four steps. Get a token. Create a task. Wait until it ends. Fetch the findings and the report. At the end, the four are combined into one shell script.

The examples were written against an ARTEX at `http://127.0.0.1:8787`. Put the password in the environment variable `ARTEX_PASSWORD`. If you type `read -rs ARTEX_PASSWORD; export ARTEX_PASSWORD`, the password remains neither on the screen nor in the shell history.

## Get a token

Pass the user name `ARTEX` and the password to `POST /api/auth/login`, and a token comes back. If you write the password in `curl`'s arguments, it is visible in `ps`, so build the body with `jq` and pass it through standard input (`-d @-`).

```console
$ BASE=http://127.0.0.1:8787
$ TOKEN=$(jq -n '{username:"ARTEX",password:env.ARTEX_PASSWORD}' \
    | curl -sS --fail-with-body -X POST $BASE/api/auth/login \
        -H 'Content-Type: application/json' -d @- | jq -r .token)
$ echo "${#TOKEN} chars, starts with ${TOKEN:0:10}"
147 chars, starts with eyJhbGciOi
```

The token is a JWT, valid for 7 days. Attach it to later requests with `Authorization: Bearer`. Without it, 401 comes back.

```console
$ curl -s -w '\n%{http_code}\n' $BASE/api/tasks
{"error":"Authentication is required"}
401
```

Attaching it every time is tedious, so make it a function. `--fail-with-body` makes `curl` end with exit code 22 on an HTTP error.

```console
$ api() { curl -sS --fail-with-body \
    -H "Authorization: Bearer $TOKEN" \
    -H 'Content-Type: application/json' "$@"; }
```

If the password is wrong, `{"error":"Incorrect username or password"}` comes back with 401. If mistakes continue in a short time, login stops temporarily. How this is handled behind a reverse proxy is in [Restricting access: bind address and CORS](../ops/network.md).

## Create a task

Pass a description and a goal to `POST /api/tasks`. The ID comes back as a string, not a number.

```console
$ ID=$(jq -n '{name: "top page headers",
    description: "Read the top page of http://acme-shop:8080/ once.",
    goal: "Record what the response headers of http://acme-shop:8080/ reveal about the server"}' \
  | api -X POST $BASE/api/tasks -d @- | tee /dev/stderr | jq -r .id)
{"id":"50","exploration_id":50,"name":"top page headers", ...(rest omitted)
$ echo $ID
50
```

The response is the whole task and is long. The output above shows only the beginning. `status` is `created` and soon changes to `running`.

The fields you can pass correspond to the "New task" sheet on the screen. What you enter on the screen becomes the API's fields as it is, so for usage see [Creating a task: goals, scope, constraints](../tasks/create.md). The differences are in the units and in the default handling.

| Field | Meaning |
|---|---|
| `description`, `goal` | The description and the goal. If the description is empty, it becomes `未命名任务` (Chinese for "unnamed task") |
| `name` | A name to tell tasks apart in the list. If omitted, the task has no name |
| `timeout_seconds` | The number of **seconds** until the timeout. The screen specifies minutes. 0 or omitted means unlimited |
| `plan_heartbeat_seconds` | The interval, in seconds, at which the planner is woken periodically. 0 or omitted gives 600. A value smaller than 600 is raised to 600 |
| `seed_first_intent` | With `true`, the description and the goal are issued as one intent right after the task is created. If omitted, `false` |
| `coverage_enabled` | The calculation of the share examined. If omitted, `true`. It is decided only at creation |
| `llm_profile_ids` | The IDs of the profiles this task uses, in order. The first is the current model. You may pass just one in `llm_profile_id` |
| `category_id` | The ID of the task's category |
| `source_task_ids` | The IDs of earlier tasks to inherit from. Up to 8 |
| `company_ids` | The IDs of companies to tie. Up to 32 |
| `intercept_rules` | Asset rules for this task only. The fields are `enabled`, `action` (`block` or `allow`), `kind`, `pattern`, and `note` |

A task created with `timeout_seconds` set to 600 had its deadline 10 minutes after it first started to run. The log said `[deadline] task 46 首次运行,截止于 2026-12-10 00:10:57`, and the first run was at 00:00:57.

If you pass blocking rules when you create the task, they become that task's rules. The `kind` names are the same as in the table of [Asset blocking: exclude targets you must not touch](../assets/blocking.md).

```console
$ jq -n '{description: "...", goal: "...", intercept_rules: [
    {enabled: true, action: "block", kind: "fuzzy_domain",
     pattern: "blocked.example.com", note: "never touch"}]}' \
  | api -X POST $BASE/api/tasks -d @- | jq -c '{id, status}'
{"id":"49","status":"created"}
$ api $BASE/api/tasks/49/intercept-rules | jq -c '.rules[] | {kind, pattern, action}'
{"kind":"fuzzy_domain","pattern":"blocked.example.com","action":"block"}
```

Wrong input comes back as 400.

- Broken JSON: `{"error":"bad json: unexpected EOF"}`
- A profile ID that does not exist: `{"error":"LLM configuration #99999 not found, or its API Key is not set"}`
- A `kind` that does not exist: `{"error":"작업 수준 가로채기 규칙이 올바르지 않습니다: Invalid kind value: domain"}`

The other errors came back in English, but only the third came back with its first half still in Korean. It means "the per-task blocking rules are not valid".

## Wait until it ends

Read `status` of `GET /api/tasks/{id}` every few seconds.

```console
$ api $BASE/api/tasks/$ID | jq -c '{id, status, completed_at}'
{"id":"50","status":"done","completed_at":"2026-12-10T00:04:47Z"}
```

The values `status` takes are `created`, `queued`, `running`, `paused`, `done`, `failed`, and `timeout`. Only three of them mean the end: `done`, `failed`, and `timeout`, and the source also treats these three as terminal states. `paused` is not an end. If nobody lifts the pause, it never changes, so put a time limit on the waiting loop.

With a different task, in which a short wait had been put into the worker, the way the status moves was observed. It was `created` right after creation, soon `running`, and finally `done`. Read every 3 seconds, `running` continued 14 times, and after 45 seconds the task became `done`.

How many goals have been met and how many findings there are can be read from the list, `GET /api/tasks`. The response is an object with `active` and `tasks`.

```console
$ api $BASE/api/tasks | jq -c --arg id "$ID" '.tasks[]
    | select(.id == $id) | {id, status, goals_met, goals_total, findings}'
{"id":"50","status":"done","goals_met":1,"goals_total":1,"findings":{"critical":0,"high":0,"medium":0,"low":1}}
```

The same fields are in the detail `GET /api/tasks/{id}` too, but the detail response does not fill them in: they are always 0, whatever the task's state. Read the counts from the list. The goals themselves can be read with `GET /api/tasks/{id}/goals`.

```console
$ api $BASE/api/tasks/$ID/goals | jq -c '.goals[] | {id, state, text}'
{"id":"267","state":"met","text":"Record what the response headers of http://acme-shop:8080/ reveal about the server"}
```

## Fetch the findings and the report

A task's findings come back as an array from `GET /api/exploration/findings?task=ID`. The findings of an earlier task that was linked are included too, read-only.

```console
$ api "$BASE/api/exploration/findings?task=$ID" \
    | jq -c '.[] | {id, finding_id, severity, name, status}'
{"id":"270","finding_id":"44","severity":"low","name":"Server header discloses the implementation and its version","status":"pending"}
```

`id` is the ID of a node in the exploration record (the graph), and `finding_id` is the ID of the finding itself. Pass `finding_id` to the API that fetches one finding and to the `ids` of an export.

If you use `task_id` instead of `task`, you can filter the overall list by task. The filters (`task_id`, `severity`, `status`, `vulnclass`, `q` (a search term), and `sort`) work only when `page` or `limit` is also passed. Without either, the filters are ignored and the findings of all tasks come back as an array (the newest 500). With `page` or `limit`, a paged object comes back.

```console
$ api "$BASE/api/exploration/findings?task_id=$ID&severity=low&page=1&limit=5" \
    | jq -c '{total, page, page_size, items: [.items[] | {id, severity}]}'
{"total":1,"page":1,"page_size":5,"items":[{"id":"44","severity":"low"}]}
```

In this form, `id` has the same value as `finding_id`.

A task's report comes back as Markdown from `GET /api/report?task=ID`. The headings and the field names are in Korean.

```console
$ api "$BASE/api/report?task=$ID" | head -n 5
# 침투 테스트 보고서: Read the top page of http://acme-shop:8080/ once.

- **작업 목표**: Record what the response headers of http://acme-shop:8080/ reveal about the server
- **생성 시각**: 2026-12-10 00:04:53
```

To export findings as CSV or JSON, use `GET /api/exploration/findings/export`. There is a worked example of how to specify it in [Findings: organize the findings](../results/findings.md).

## Combine them into one script

Everything so far is combined into one script. It takes a description and a goal as arguments, prints the findings one per line when the task ends, and saves the report to `report-ID.md`. Progress goes to standard error.

```bash
#!/usr/bin/env bash
# usage: ARTEX_PASSWORD=... ./run-task.sh DESCRIPTION GOAL
set -euo pipefail

BASE=${ARTEX_URL:-http://127.0.0.1:8787}
: "${ARTEX_PASSWORD:?set ARTEX_PASSWORD}"

TOKEN=$(jq -n '{username:"ARTEX",password:env.ARTEX_PASSWORD}' \
  | curl -sS --fail-with-body -X POST "$BASE/api/auth/login" \
      -H 'Content-Type: application/json' -d @- \
  | jq -r .token)

api() {
  curl -sS --fail-with-body -H "Authorization: Bearer $TOKEN" \
    -H 'Content-Type: application/json' "$@"
}

ID=$(jq -n --arg d "$1" --arg g "$2" \
    '{name:"api task", description:$d, goal:$g}' \
  | api -X POST "$BASE/api/tasks" -d @- | jq -r .id)
echo "created task $ID" >&2

while :; do
  STATUS=$(api "$BASE/api/tasks/$ID" | jq -r .status)
  echo "status: $STATUS" >&2
  case $STATUS in done|failed|timeout) break ;; esac
  sleep 5
done

api "$BASE/api/exploration/findings?task=$ID" \
  | jq -r '.[] | [.finding_id, .severity, .name] | @tsv'
api "$BASE/api/report?task=$ID" > "report-$ID.md"
echo "saved report-$ID.md" >&2
```

The waiting loop in this script has no limit. A `paused` task never ends, so when you use it for real, put a time limit on the whole script, for example `timeout 3600 ./run-task.sh ...`.

When it runs, it prints as follows. Only the findings lines are on standard output, and the rest is on standard error.

```console
$ ARTEX_PASSWORD=... ./run-task.sh \
    'Read the top page of http://acme-shop:8080/ once.' \
    'Record what the response headers of http://acme-shop:8080/ reveal about the server'
created task 48
status: created
status: running
status: running
status: running
status: running
status: running
status: running
status: running
status: running
status: done
42	low	Server header discloses the implementation and its version
saved report-48.md
```

`ARTEX_PASSWORD=...` in the example leaves out the value. In practice, put it in the environment, or attach it before the command.

## What failure looks like

A `curl` with `--fail-with-body` returns an HTTP error as exit code 22. A script with `set -e` stops there. It stops in the middle of a pipe, so the body of the error does not appear on the screen.

| Situation | What appears on screen | Exit code |
|---|---|---|
| Wrong password | `curl: (22) The requested URL returned error: 401` | 22 |
| `ARTEX_PASSWORD` is not set | `./run-task.sh: line 6: ARTEX_PASSWORD: set ARTEX_PASSWORD` | 1 |
| ARTEX is unreachable | `curl: (7) Failed to connect to 127.0.0.1 port 9 after 0 ms: Could not connect to server` | 7 |

When you want to read the body, send the same request on its own, without `-sS --fail-with-body`. With `curl -i`, you can also see the response headers.

## What to know

- IDs come back as strings. When you compare them with `jq`, pass them with `--arg`, as in `select(.id == $id)`.
- The ends are the three states `done`, `failed`, and `timeout`. `paused` is not an end, so put a limit on the waiting loop.
- Read the counts of goals and findings from the list. In the detail response, they were 0 whatever the task's state.
- `timeout_seconds` is in seconds. The screen specifies minutes.
- The report's headings are in Korean. When you hand the report over, rewrite the headings.
- A token is valid for 7 days. A script that runs for a long time should log in again when the token expires.
- There is only one account, `ARTEX`, so with a token you can do every operation. Treat the token as seriously as the password.

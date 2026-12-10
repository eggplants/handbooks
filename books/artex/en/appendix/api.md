# API routes

Every button on the screen calls ARTEX's API. The same routes can be called from `curl`, and many of this book's examples were taken that way. There were 260 routes registered in the source (counted from the `mux.HandleFunc` calls under `server/`, with the nine side-question routes expanded). This page arranges them by what they do.

The routes that are called in this book's chapters have had their input and output checked. The other descriptions were only read off the handler names and the comments in the source. Try a route in a verification environment before you use it.

## How to connect

All routes are under `/api/`. The base URL is the same as the screen's, `http://127.0.0.1:8787`. Only four routes work without a token: `GET /api/auth/status`, `POST /api/auth/init`, `POST /api/auth/login`, and `GET /api/health`. `POST /api/auth/change-password` skips the common authentication check, but its handler checks the token itself and returns 401 without one. The screen's static files (`/` and others) are also returned without authentication. What is protected is the API calls.

The token is received with `POST /api/auth/login` ([Create a task from the API with `curl` and `jq`](../recipes/api-task.md)). If you pass no token or an invalid one, both give 401.

```console
$ curl -s http://127.0.0.1:8787/api/tasks
{"error":"Authentication is required"}
$ curl -s -H 'Authorization: Bearer abc' http://127.0.0.1:8787/api/tasks
{"error":"The token is invalid or has expired"}
```

There are three ways to pass the token. All of them returned `200`.

```console
$ curl -s -o /dev/null -w '%{http_code}\n' \
    -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/stats
200
$ curl -s -o /dev/null -w '%{http_code}\n' \
    -H "Cookie: artex_token=$TOKEN" http://127.0.0.1:8787/api/stats
200
$ curl -s -o /dev/null -w '%{http_code}\n' \
    "http://127.0.0.1:8787/api/stats?token=$TOKEN"
200
```

`?token=` is a route for SSE connections (the comment in the source says only `for SSE connections`). The browser's `EventSource` cannot attach headers, so it is used in their place. It goes into the URL, so if you put a reverse proxy in front, the token can remain in its access log. With `curl`, pass it in a header.

The body of an error has the form `{"error":"…"}`. If the body cannot be read as JSON, the result is 400.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" \
    -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tasks -d '{'
{"error":"bad json: unexpected EOF"}
```

A route under `/api/` that does not exist returns a plain-text 404, not JSON. The original error messages in the source are split among Korean, English, and Chinese. Those that are in the translation table are returned replaced with a translation into the server's `output_language` (`en` in the verification environment). Those that are not in the table come out as they are in the source (mostly English, and some Korean or Chinese). Some IDs are passed as strings and returned as strings (a task's `id`, `agent_id`, and so on). Four routes stream over SSE: `/api/logs/stream`, `/api/update/stream`, `/api/exploration/activity/stream`, and `/api/side-questions/{requestID}/events`. They can be read with `curl -N`.

## Authentication and status

These are the routes for the password and the token. How to decide the password is in [First-time setup: set the administrator password](../basics/setup.md), and how to change it and what to do when you forget it are in [When you forget the password](../ops/password.md).

| Route | What it does |
|---|---|
| `GET /api/auth/status` | Returns whether the password has been decided. No authentication is needed |
| `POST /api/auth/init` | Decides the first administrator password. The setup token is needed. No authentication is needed |
| `POST /api/auth/login` | Takes the user name and the password and returns a token. No authentication is needed |
| `POST /api/auth/change-password` | Changes the password. A token and `old_password` are needed. After the change, all the earlier tokens stop working, and a new token is returned |
| `GET /api/health` | Returns that ARTEX is alive, along with its version. No authentication is needed |
| `GET /api/stats` | The state of the engine, whether an LLM setting exists, and the counts of traffic and assets |
| `GET /api/logs` | The latest logs, from the buffer in memory |
| `GET /api/logs/history` | The older logs, from the database |
| `GET /api/logs/stream` | Keeps streaming the log over SSE |
| `GET /api/update/check` | Asks GitHub whether a new version exists |
| `POST /api/update/apply` | Applies the update |
| `POST /api/update/rollback` | Goes back to the previous version |
| `GET /api/update/stream` | Streams the progress of the update over SSE |

## Task list and operations

How to create a task is in [Creating a task: goals, scope, constraints](../tasks/create.md) and [Create a task from the API with `curl` and `jq`](../recipes/api-task.md), and how to stop a task and tidy up are in [Pause, resume, delete, and archive](../tasks/control.md).

| Route | What it does |
|---|---|
| `GET /api/tasks` | The list of tasks. Returned as `{"active", "tasks"}` |
| `POST /api/tasks` | Creates a task |
| `GET /api/tasks/{id}` | The details of one task. The counts of goals and findings (`goals_total`, `goals_met`, `findings`) are 0 whatever the task's state (the list is correct) |
| `PATCH /api/tasks/{id}` | Edits attributes such as the name |
| `DELETE /api/tasks/{id}` | Deletes a task |
| `POST /api/tasks/{id}/control` | Pauses and resumes |
| `POST /api/tasks/control/batch` | Pauses or resumes several tasks at once. `action` is `pause` or `resume` |
| `POST /api/active` | Decides which task the screen opens. The body is `{"id": "…"}`. Neither a paused task nor a completed task changed its state |
| `PATCH /api/tasks/{id}/category` | Changes a task's category |
| `POST /api/tasks/category/batch` | Moves the selected tasks to one category at once |
| `GET /api/task-categories` | The list of categories |
| `POST /api/task-categories` | Creates a category |
| `PATCH /api/task-categories/{id}` | Renames a category |
| `DELETE /api/task-categories/{id}` | Deletes a category |
| `GET /api/task-templates` | The list of templates |
| `POST /api/task-templates` | Creates a template |
| `PATCH /api/task-templates/{id}` | Edits a template |
| `DELETE /api/task-templates/{id}` | Deletes a template |
| `POST /api/tasks/{id}/archive` | Accepts the archiving of a task. It returns `202`, and the actual processing proceeds later |
| `POST /api/tasks/archive/batch` | Archives several tasks at once |
| `GET /api/task-archives` | The list of archives |
| `GET /api/task-archives/{id}` | The details of one archive |
| `POST /api/task-archives/{id}/restore` | Restores a task from an archive |
| `POST /api/task-archives/restore/batch` | Restores several archives at once |
| `DELETE /api/task-archives/{id}` | Deletes an archive |
| `POST /api/task-archives/delete/batch` | Deletes several archives at once |

## Task goals, constraints, scope, and LLM

How goals and constraints take effect is in [The task screen: follow the progress](../tasks/detail.md), and the per-task asset rules are in [Asset blocking: exclude targets you must not touch](../assets/blocking.md).

| Route | What it does |
|---|---|
| `GET /api/tasks/{id}/goals` | The list of goals |
| `POST /api/tasks/{id}/goals` | Adds a goal. A finished or stopped task starts moving again |
| `PATCH /api/tasks/{id}/goals/{gid}` | Edits a goal. The task also starts moving again |
| `DELETE /api/tasks/{id}/goals/{gid}` | Deletes a goal. The task does not start moving |
| `GET /api/tasks/{id}/constraints` | The list of "Behavior Constraints" |
| `POST /api/tasks/{id}/constraints` | Adds a constraint. The planner is not told |
| `PATCH /api/tasks/{id}/constraints/{cid}` | Edits a constraint |
| `DELETE /api/tasks/{id}/constraints/{cid}` | Deletes a constraint |
| `GET /api/tasks/{id}/scope` | The list of the permitted scope |
| `POST /api/tasks/{id}/scope` | Adds to the scope |
| `DELETE /api/tasks/{id}/scope/{sid}` | Deletes a scope entry |
| `GET /api/tasks/{id}/intercept-rules` | The list of asset block / allow rules for this task only |
| `POST /api/tasks/{id}/intercept-rules` | Adds an asset rule |
| `PUT /api/tasks/{id}/intercept-rules/{rid}` | Edits an asset rule |
| `DELETE /api/tasks/{id}/intercept-rules/{rid}` | Deletes an asset rule |
| `POST /api/tasks/{id}/intercept-rules/{rid}/toggle` | Switches an asset rule on and off |
| `PUT /api/tasks/{id}/llm` | Assigns LLM profiles to a task |
| `GET /api/tasks/{id}/llm/resolution` | Which profile each role of the task resolves to |

## Intents and workers

An intent is the direction to investigate next ([Two graphs: the exploration record and the asset map](../how/graphs.md)). Instructions to a worker are in [Chat: instruct a running task](../tasks/chat.md).

| Route | What it does |
|---|---|
| `POST /api/tasks/{id}/intents/{iid}/control` | Pauses, resumes, or cancels an intent. `action` is `pause`, `resume`, or `cancel`. Canceling needs `reason`, and `mode` is `soft` (the default) or `hard` |
| `POST /api/tasks/{id}/intents/{iid}/messages` | Sends a message to the worker in charge of that intent. Accepted only while the intent is paused and the task is running (otherwise 409). The message is at most 4000 characters, and `request_id` is 1-128 characters (letters, digits, `-`, `_`, `.`, and `:`) |
| `POST /api/tasks/{id}/intents/{iid}/rerun` | Runs an intent in the `blocked`, `exhausted`, or `stopped` state again |
| `POST /api/tasks/{id}/intents/rerun-blocked` | Runs all the `blocked` intents again at once |
| `GET /api/exploration/frontier` | The intents waiting to be started. Takes `task` and `limit` |
| `GET /api/exploration/intents` | The list of intents |
| `GET /api/exploration/graph` | The exploration graph |
| `GET /api/exploration/nodes` | Returns the graph's nodes in pages, with the connecting edges and the neighboring nodes attached |
| `GET /api/exploration/activity` | The log of the task's activity: the most recent part |
| `GET /api/exploration/activity/history` | The log of activity: the past part |
| `GET /api/exploration/activity/stream` | Streams the activity over SSE |
| `GET /api/exploration/activity/{seq}` | The detailed contents of one activity |
| `GET /api/exploration/main-sessions` | The list of the segments of the main agent's conversation |
| `POST /api/exploration/main-session/new` | Starts the main agent's conversation in a new segment. The graph, the assets, and the goals remain as they are |
| `GET /api/exploration/tokens` | The token usage of the main agent, the planner, and each worker |

## Findings and reports

How to read findings is in [Findings: organize the findings](../results/findings.md), and the reports are in [Reports: a report per finding](../results/reports.md). A finding has a node number (`id`) and a saved number (`finding_id`). Pass `finding_id` to every route that handles one finding (everything under `/api/exploration/findings/{id}`) and to the export.

| Route | What it does |
|---|---|
| `GET /api/exploration/findings` | The list of findings. With `task`, that task's findings come back as an array. Without it, the findings overall come back, and the result has the form `{items, total, page, page_size}` only when `page` or `limit` is given |
| `GET /api/exploration/findings/groups` | The findings grouped by task |
| `GET /api/exploration/findings/asset-tree` | A tree by asset: the assets that have findings, and their ancestors |
| `GET /api/exploration/findings/stats` | The aggregated findings |
| `GET /api/exploration/findings/export` | Exports findings. `format` is required. `ids` (a list of `finding_id` values) is read only when `scope=selected` |
| `GET /api/exploration/findings/{id}` | The details of one finding |
| `GET /api/exploration/findings/{id}/lineage` | The path that led to the finding: the subgraph from the root to the finding |
| `POST /api/exploration/findings/{id}/deepen` | Creates a high-priority intent that digs deeper into the finding. A completed task starts moving or waits for its turn |
| `GET /api/exploration/findings/{id}/retests` | The list of the finding's retests |
| `POST /api/exploration/findings/{id}/retests` | Starts a retest |
| `GET /api/exploration/findings/retests/active` | The retests that are running |
| `PATCH /api/exploration/findings/{id}` | Edits the finding's status and other fields |
| `DELETE /api/exploration/findings/{id}` | Deletes a finding |
| `GET /api/exploration/findings/{id}/traffic` | The list of the traffic tied to the finding |
| `POST /api/exploration/findings/{id}/traffic` | Ties traffic to the finding |
| `PATCH /api/exploration/findings/{id}/traffic/{binding_id}` | Edits a tie |
| `DELETE /api/exploration/findings/{id}/traffic/{binding_id}` | Removes a tie |
| `PUT /api/exploration/findings/{id}/traffic/order` | Sets the order of the tied traffic |
| `GET /api/exploration/findings/{id}/traffic/{binding_id}` | The details of the request and the response of the tied traffic |
| `GET /api/exploration/findings/{id}/traffic/{binding_id}/body` | The body of the tied traffic |
| `GET /api/report` | The task's report. Returned as Markdown. Takes `task` |

## Assets and companies

The list and registration are in [Assets: list what was found](../assets/assets.md), and blocking is in [Asset blocking: exclude targets you must not touch](../assets/blocking.md). `POST /api/assets` is outside the blocking rules.

| Route | What it does |
|---|---|
| `GET /api/assets` | The list of assets |
| `GET /api/assets/counts` | The count of assets by kind |
| `POST /api/assets` | Registers an asset |
| `DELETE /api/assets` | Deletes assets |
| `GET /api/companies` | The list of companies |
| `POST /api/companies` | Creates a company |
| `GET /api/companies/{id}` | The details of one company |
| `DELETE /api/companies/{id}` | Deletes a company |
| `POST /api/companies/{id}/scope` | Adds to a company's scope |
| `POST /api/companies/reattribute` | Reassigns assets to companies |
| `GET /api/tasks/{id}/coverage` | The progress of asset testing: the total, the number tested, and the rest |
| `GET /api/tasks/{id}/coverage-graph` | The graph of asset coverage |
| `GET /api/tasks/{id}/asset-refs` | The intents, facts, and findings tied to an asset |
| `GET /api/tasks/{id}/intent-assets` | The assets tied to intents |
| `POST /api/tasks/{id}/assets` | Ties an asset to a task |
| `DELETE /api/tasks/{id}/assets/{assetID}` | Removes the tie of an asset |
| `GET /api/asset-intercept/rules` | The list of Asset blocking rules |
| `POST /api/asset-intercept/rules` | Adds a rule |
| `PUT /api/asset-intercept/rules/{id}` | Edits a rule |
| `DELETE /api/asset-intercept/rules/{id}` | Deletes a rule |
| `POST /api/asset-intercept/rules/{id}/toggle` | Switches a rule on and off |
| `GET /api/sync/scopesentry/status` | The state of the sync with ScopeSentry |
| `POST /api/sync/scopesentry/datasource` | Saves the URL and the API key of the sync source |
| `GET /api/sync/scopesentry/projects` | The list of projects at the sync source |
| `GET /api/sync/scopesentry/tasks` | The list of tasks at the sync source |
| `POST /api/sync/scopesentry/sync` | Imports assets |

## Traffic records

How to read the records is in [Traffic: record traffic as evidence](../results/traffic.md).

| Route | What it does |
|---|---|
| `GET /api/traffic` | The list of recorded traffic |
| `GET /api/traffic/hosts` | The aggregation by host |
| `DELETE /api/traffic` | Deletes the traffic of every host whose name contains the `host` string. `host` is required |
| `DELETE /api/traffic/hosts` | Deletes the traffic of the selected hosts |
| `DELETE /api/traffic/all` | Deletes all the traffic |
| `GET /api/traffic/exchange` | The request and the response of one exchange |
| `GET /api/traffic/blob` | Fetches a body as it is. Pass `hash`. It comes back as a download |

## Chat and conversations

The task's Chat is in [Chat: instruct a running task](../tasks/chat.md). The `/btw` routes for side questions have the same form in three places: the main agent, a worker, and a conversation.

| Route | What it does |
|---|---|
| `POST /api/chat` | Sends a message to the task's main agent. Takes `task`. The body is `message`, `attachments`, and `seg` |
| `POST /api/chat/upload` | Uploads a file to attach to Chat |
| `GET /api/chat/mentions` | Searches for what can be called with `@`. Takes `kind` and `q` |
| `GET /api/tasks/{id}/chat/status` | Whether the main agent is in the middle of answering |
| `POST /api/tasks/{id}/chat/stop` | Stops the answer in progress |
| `GET /api/conversations` | The list of conversations (Chat in the sidebar) |
| `POST /api/conversations` | Creates a conversation |
| `POST /api/conversations/delete/batch` | Deletes several conversations at once |
| `PATCH /api/conversations/{id}` | Renames a conversation |
| `PATCH /api/conversations/{id}/profile` | Changes the LLM profile a conversation uses |
| `DELETE /api/conversations/{id}` | Deletes a conversation |
| `GET /api/conversations/{id}/messages` | The list of a conversation's messages |
| `POST /api/conversations/{id}/messages` | Sends a message to a conversation |
| `POST /api/conversations/{id}/stop` | Stops a conversation's answer |
| `GET /api/conversations/{id}/messages/{seq}` | The details of one message |
| `GET /api/tasks/{id}/chat/side-questions` | The history of side questions to the main agent |
| `POST /api/tasks/{id}/chat/side-questions` | Asks a side question |
| `DELETE /api/tasks/{id}/chat/side-questions` | Clears the history of side questions and stops the one that is being answered |
| `GET /api/tasks/{id}/intents/{iid}/side-questions` | The history of side questions to a worker |
| `POST /api/tasks/{id}/intents/{iid}/side-questions` | Asks a worker a side question |
| `DELETE /api/tasks/{id}/intents/{iid}/side-questions` | Clears the history of side questions to a worker, and also stops the one being answered |
| `GET /api/conversations/{id}/side-questions` | The history of side questions to a conversation |
| `POST /api/conversations/{id}/side-questions` | Asks a conversation a side question |
| `DELETE /api/conversations/{id}/side-questions` | Clears the history of side questions to a conversation, and also stops the one being answered |
| `GET /api/side-questions/{requestID}/events` | Streams the answer to a side question over SSE |
| `POST /api/side-questions/{requestID}/cancel` | Cancels a side question |

## LLM and tokens

How to register a connection is in [LLM: register a model connection](../basics/llm.md) and [LLM profiles: a connection per model](../llm/profiles.md), the pool and retries are in [Pool, retries, and rate limits](../llm/pool.md), and the records are in [Tool runs and LLM records: investigate what happened afterwards](../results/audit.md).

| Route | What it does |
|---|---|
| `GET /api/llm` | The enabled LLM setting |
| `POST /api/llm` | Saves an LLM setting |
| `POST /api/llm/test` | Tests a connection. It is cut off at 30 seconds |
| `POST /api/llm/models` | Fetches the list of models from the other side's `/models` |
| `GET /api/llm/profiles` | The list of profiles |
| `POST /api/llm/profiles` | Saves a profile |
| `DELETE /api/llm/profiles/{id}` | Deletes a profile |
| `POST /api/llm/profiles/active` | Decides which profile to enable |
| `GET /api/llm/retry-policy` | The retry policy |
| `POST /api/llm/retry-policy` | Saves the retry policy |
| `GET /api/llm/pool` | The state of the pool |
| `POST /api/llm/pool/reset` | Resets the state of the pool |
| `GET /api/llm/records` | The list of LLM records |
| `DELETE /api/llm/records` | Deletes the LLM records of the task given in `task`. `task` is required |
| `GET /api/llm/records/tasks` | The list of tasks that have LLM records |
| `GET /api/llm/records/by-model` | The token totals by model. `task` is required |
| `GET /api/llm/records/{id}` | The details of one LLM record |
| `GET /api/tokens/daily` | The daily token usage. Dates are in UTC. `days` sets the number of days, and the default is 30 |
| `GET /api/tokens/conversations` | The token totals by conversation |
| `GET /api/tokens/usage` | The usage by profile: the total over all time and a daily breakdown |
| `GET /api/commands` | The list of tool runs |
| `GET /api/commands/stats` | The number of calls by tool. Counted with the same filters as the list |

## Agents and tools

How to tune prompts and tools is in [Agents: tune prompts and tools](../extend/agents.md) and [Skills, MCP, and Tools: add tools](../extend/skills-mcp-tools.md).

| Route | What it does |
|---|---|
| `GET /api/agents` | The list of agents |
| `POST /api/agents` | Creates a custom agent. Pass a key, a name, and a description |
| `GET /api/agents/{key}` | The settings and the prompt of one agent |
| `PATCH /api/agents/{key}` | Edits the name and the description |
| `DELETE /api/agents/{key}` | Deletes an agent |
| `PUT /api/agents/{key}/config` | Saves an agent's settings |
| `PUT /api/agents/{key}/prompt` | Saves a new version of the prompt. Pass `Template` and `Note`, and the version number comes back |
| `POST /api/agents/{key}/prompt/reset` | Returns the prompt to the built-in version |
| `GET /api/agents/{key}/prompts` | The list of the prompt's versions |
| `GET /api/agents/{key}/variables` | The list of variables that can be inserted into the prompt |
| `POST /api/agents/{key}/prompt/preview` | Shows the result with the variables inserted |
| `PUT /api/agents/{key}/wrapup` | Saves the "Wrap-up prompt" |
| `POST /api/agents/{key}/wrapup/reset` | Returns the "Wrap-up prompt" to the built-in text |
| `PUT /api/agents/{key}/wrapup/task-timeout` | Saves the "Task timeout wrap-up" |
| `POST /api/agents/{key}/wrapup/task-timeout/reset` | Returns the "Task timeout wrap-up" to the built-in text |
| `GET /api/agents/{key}/triggers` | The list of an agent's triggers |
| `POST /api/agents/{key}/triggers` | Creates a trigger |
| `PATCH /api/triggers/{id}` | Edits a trigger |
| `DELETE /api/triggers/{id}` | Deletes a trigger |
| `GET /api/agents/{key}/visibility` | The MCP servers and skills shown to an agent |
| `PUT /api/agents/{key}/visibility` | Replaces both the MCP servers and the skills shown, as a whole |
| `GET /api/tools` | The list of tools: the built-in ones and the ones you made |
| `PUT /api/tools/{key}` | Edits the settings of a built-in tool |
| `POST /api/tools/{key}/reset` | Returns a tool's settings to the built-in state |
| `POST /api/tools/custom` | Creates a custom tool |
| `POST /api/tools/custom/test` | Runs a definition that has not been saved, just once. Pass `kind`, `exec`, and `params` |
| `PUT /api/tools/custom/{key}` | Edits a custom tool |
| `DELETE /api/tools/custom/{key}` | Deletes a custom tool |
| `GET /api/mcp` | The list of MCP servers |
| `POST /api/mcp` | Saves an MCP server. Only when it is newly added and enabled, ARTEX looks for its tools on the spot (not on an update) |
| `DELETE /api/mcp/{id}` | Deletes an MCP server |
| `GET /api/mcp/{id}/tools` | The list of tools the server has |
| `POST /api/mcp/{id}/refresh` | Looks for the list of tools again |
| `GET /api/skills` | The list of skills |
| `POST /api/skills` | Creates a skill |
| `POST /api/skills/upload` | Uploads a skill as a zip. With `overwrite=true`, one with the same name is replaced |
| `DELETE /api/skills/{name}` | Deletes a skill |
| `GET /api/skills/missing` | The names of skills that an agent asked for but that did not exist |
| `GET /api/skills/{name}/usage` | How a skill is used |
| `PUT /api/skills/{name}/meta` | Edits a skill's description and other fields |
| `POST /api/skills/{name}/dirs` | Creates a directory inside a skill |
| `GET /api/skills/{name}/files` | The list of a skill's files |
| `GET /api/skills/{name}/files/{file...}` | Reads a file |
| `PUT /api/skills/{name}/files/{file...}` | Writes a file |
| `DELETE /api/skills/{name}/files/{file...}` | Deletes a file or a directory |
| `GET /api/visibility/{kind}/{id}` | The agents that can see that resource (an MCP server, for example) |
| `POST /api/visibility/toggle` | Switches whether a resource is shown to an agent or hidden from it |
| `GET /api/visibility/skill/{name}` | The agents that can see that skill |
| `POST /api/visibility/skill/toggle` | Switches whether a skill is shown to an agent or hidden from it |

## Tool interception and approvals

The rules and the approvals are in [Intercept rules: stop a tool run and check it](../safety/intercept-rules.md) and [Approvals: answer a request that waits for approval](../safety/approvals.md). To answer a request that waits for approval, pass `allowed` or `denied` in `decision`.

| Route | What it does |
|---|---|
| `GET /api/intercept/rules` | The list of Intercept rules |
| `POST /api/intercept/rules` | Adds a rule |
| `PUT /api/intercept/rules/{id}` | Edits a rule |
| `DELETE /api/intercept/rules/{id}` | Deletes a rule |
| `POST /api/intercept/rules/{id}/toggle` | Switches a rule on and off |
| `GET /api/intercept/pending` | The list of requests waiting for approval |
| `GET /api/intercept/pending/{id}` | One request waiting for approval |
| `POST /api/intercept/pending/{id}/decide` | Answers a request waiting for approval |
| `GET /api/intercept/history` | The history of judgments |
| `GET /api/intercept/history/{id}` | The details of one judgment |
| `GET /api/intercept/history/{id}/execution` | The original call that was run after a judgment, and its result |
| `GET /api/intercept/task/{taskID}` | The list of judgments by task |
| `GET /api/intercept/tool-config` | The settings of the range (the tools) to intercept |
| `PUT /api/intercept/tool-config` | Saves the range to intercept |
| `GET /api/intercept/judge` | The settings of the judgment by a model |
| `PUT /api/intercept/judge` | Saves the settings of the judgment by a model |
| `GET /api/audit` | The audit records that the task's guard left, and their attribution. Takes `task` |

## Notifications

Destinations and delivery are in [Notifications: tell the outside world about results](../extend/notify.md).

| Route | What it does |
|---|---|
| `GET /api/notify/meta` | The options such as the kinds of notification |
| `GET /api/notify/channels` | The list of notification destinations (channels) |
| `POST /api/notify/channels` | Creates a channel |
| `PATCH /api/notify/channels/{id}` | Edits a channel |
| `DELETE /api/notify/channels/{id}` | Deletes a channel |
| `POST /api/notify/channels/{id}/test` | Sends a test notification |
| `GET /api/notify/deliveries` | The history of deliveries |
| `POST /api/notify/deliveries/{id}/retry` | Retries a failed delivery |

## Settings and working files

The setting keys are in [Setting keys](settings.md), the screen is in [System settings: global defaults](../system/settings.md), and the working files are in [Workspace: work with the working files](../system/workspace.md).

| Route | What it does |
|---|---|
| `GET /api/settings` | Reads the overall settings |
| `PUT /api/settings` | Writes settings. Only the keys you pass change |
| `POST /api/settings/web-search/test` | Tests the web search settings |
| `POST /api/settings/python/detect` | Looks for the Python path again and saves it |
| `GET /api/workspace/list` | The contents of a directory |
| `GET /api/workspace/read` | Reads a file |
| `POST /api/workspace/write` | Writes a file |
| `POST /api/workspace/mkdir` | Creates a directory |
| `DELETE /api/workspace/delete` | Deletes a file or a directory |
| `GET /api/workspace/download` | Downloads |
| `POST /api/workspace/upload` | Uploads |
| `POST /api/gc` | Does nothing. According to the comment in the source, it is not implemented yet |

## What to know

- Only four routes work without a token: `GET /api/auth/status`, `POST /api/auth/init`, `POST /api/auth/login`, and `GET /api/health`. `POST /api/auth/change-password` has its handler check the token itself and returns 401 without one. The screen's static files are also returned without authentication.
- The token can be passed in `Authorization: Bearer`, in the `artex_token` cookie, or in `?token=`. `?token=` stays in the URL, so do not use it with `curl`.
- A finding has two kinds of numbers (`id` and `finding_id`). Pass `finding_id` to every route that handles one finding (everything under `/api/exploration/findings/{id}`) and to the export.
- `POST /api/assets` does not go through the asset blocking rules ([Asset blocking: exclude targets you must not touch](../assets/blocking.md)).
- `PUT /api/settings` returns no error for a key that does not exist. It ignores the key and returns the whole set of settings.
- Error messages are translated into the server's output language, but those that are not in the translation table come out as they are in the source (mostly English, and some Korean or Chinese).
- `POST /api/gc` does nothing.
- What this book checked for input and output is the routes touched in the chapters. The other descriptions were read off the source.

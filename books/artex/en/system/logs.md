# Logs: read the server log

The container of the receiver that had been set as the notification destination was stopped, and one finding was produced. A few tens of seconds later, a single red line appeared on the "Logs" screen. Its tag was `notify`, and its body began with the Chinese for "delivery failed" (`投递失败`), followed by the channel number, the number of times the retries were used up, and the failure reason in Korean. All the other lines were gray, and each recorded one step of a task's activity.

![The Logs page. At the top are a filter field and the buttons All, info, warn, error, Pause, and Clear, and at the top right are the counts 518 lines, 1 warnings, and 11 errors. Below, the time, the tag, and the body line up, and only the notify line is red](../images/screen-logs.png)

This screen shows the logs that ARTEX's server emits, as they are. As a clue to what is going on inside ARTEX, it is the handiest.

## Logs go to three places

The server's logs are emitted by Go's standard logger. ARTEX sends that output to three places.

| Destination | Contents | Use |
|---|---|---|
| Standard error | A one-line entry with the date and time. It can be read with `docker logs artex` | Collect it as Docker's or systemd's log |
| An in-memory buffer | The newest 3,000 lines. The "Logs" screen reads this | Watching in real time on the screen |
| PostgreSQL's `server_logs` | Most of the lines that were emitted. Written asynchronously | Going back through old logs on the screen, even after a restart |

All three hold nearly the same lines. The database does not keep lines that arrive when its write queue is full, or lines emitted before the database is connected. A line on standard error begins with a date and time such as `2026/12/09 23:02:59`.

```console
$ docker logs artex 2>&1 | tail -2
2026/12/09 23:02:59 [planner] task 41 规划中…(edge 触发)
2026/12/09 23:02:59 [planner] task 41 判定目标达成: 所有 1 个目标均已 met（最后由 goal 222 触发）
```

At startup, the screen restores the most recent 100 lines from the database. That is why lines from before the restart remain near the top of the screen even after you restart ARTEX.

## How to use the screen

At the top are a filter field and level buttons.

| Operation | What it does |
|---|---|
| The input field | Filters by a string in the body and the tag |
| All, info, warn, error | Filters by level |
| Pause | Stops the flow. Lines that arrive while it is stopped do not enter the screen. Even after you resume, they are not shown retroactively |
| Clear | Erases the lines on the screen. The server's log is not erased |
| The numbers at the top right | The number of lines loaded on the screen, and the numbers of warnings and errors |
| "Load older logs" at the very top | Loads older lines from the database, 200 lines at a time |

The circle at the head of a line is the color of the level. Gray is `info`, orange is `warn`, and red is `error`, and on a red line the body is also red. The tag is the `[…]` at the head of the line, taken out as a small label. The `[…]` does not remain in the body that follows the label. The time is shown in the browser's time zone. The `ts` in the API response is in RFC 3339 form, in the time zone of the machine that runs ARTEX (UTC by default in a container).

### The level is decided by the words

A line's level is not decided by the side that emits the log. ARTEX guesses it from the words in the body.

| Level | Words in the body |
|---|---|
| `error` | `fatal`, `panic`, `error`, `err:`, `失败`, `丢弃`, `拒绝`, `✕`, `不可达` |
| `warn` | `warn`, `disabled`, `禁用`, `skip`, `stopped`, `⚠`, `重试` |
| `info` | Lines that match none of them |

`error` is checked first. For example, the record of an LLM switch quotes the original error sentence (`status 402`), so its body contains `error`, and it appears in the red of `error`. In fact, it is a record that rotation worked correctly. A red line does not necessarily mean a failure.

## Tags, and lines you often see

The tag at the head of a line shows the part that emitted the log. The main ones seen during the verification are below. Most log bodies are in Chinese, with English and Korean mixed in.

| Tag | When it appears | An actual line |
|---|---|---|
| `task` | A task is created | `新建任务 #41 «…» 目标: …` (new task #41; goal: …) |
| `seed` | The target site is registered | `task 41: 目标站点 http://acme-shop:8080` (target site) |
| `planner` | The planner's planning, and goal judgment | `task 41 规划中…(edge 触发)` (planning; triggered by an edge), `task 41 判定目标达成: 所有 1 个目标均已 met（最后由 goal 222 触发）` (goal achievement judged: all 1 goals are `met`; last triggered by goal 222) |
| `worker work#N` | Worker N receives and finishes an intent | `task 41 意图 #223 结束: done (写回 事实1 资产0 漏洞1)` (intent #223 ended as `done`; wrote back 1 fact, 0 assets, 1 vulnerability) |
| `goals` | Goal decomposition | `task 7: LLM 目标拆解无产出，回退为「原始目标作为单目标」` (the goal decomposition produced nothing, so the original goal is used as a single goal) |
| `engine` | Building an LLM provider | `built provider for LLM profile 1 (openai / stub-model)` |
| `llmpool` | Rotation switches and cut-offs | The lines quoted in [Pool, retries, and rate limits](../llm/pool.md) |
| `llm-test` | A connection test | `openai / stub-model @ http://llm:9000/fail402/v1 — 尝试 1/1 HTTP 402` (attempt 1 of 1, HTTP 402). The response body follows on the next line |
| `mcp` | MCP tool discovery | `from echo-lab, discovered and cached 1 tool(s)` |
| `auth` | Initialization of the administrator password | `admin password initialised (client=172.19.0.6:36780)` |
| `manager` | Restoring at startup | `reloaded 1 task(s) from PG` |
| `notify` | A notification delivery failed | `投递失败 channel=4 kind=webhook 永久失败=0 重试耗尽=1 待重试=0: …` (delivery failed; permanent failures 0, retries used up 1, waiting to retry 0) |

When you run one task, the log lines up in a fixed flow, in the order `task`, `seed`, `planner`, `worker`. The task number (`task 41`) is in the lines, so even when several tasks run at the same time, if you enter `task 41` in the filter, you can follow the flow of just one task.

## Read it through the API

The same logs as on the screen can be read with three APIs.

| Route | What it returns |
|---|---|
| `GET /api/logs?since=<seq>&limit=<n>` | The most recent lines of the in-memory buffer (those newer than `since`). The default `limit` is 500. `{items, cursor}` |
| `GET /api/logs/history?before=<db_id>&limit=<n>` | Older lines from the database. The upper limit of `limit` is 500. `{items, has_more}`. If you omit `before`, it starts from the newest line |
| `GET /api/logs/stream?since=<seq>` | Keeps streaming the same lines over Server-Sent Events. It sends the lines newer than `since` together, and after that sends each new line as it appears. Every 20 seconds, an empty line that keeps the connection alive is inserted |

Every line has the same shape: `seq` (the buffer's serial number), `db_id` (the database's number; it is not attached to a line that has not been written yet), `ts`, `level`, `tag`, and `text`.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/logs?limit=3' | jq -c '.items[]'
{"seq":516,"ts":"2026-12-09T23:02:58Z","level":"info","tag":"worker work#2","text":"[worker work#2] task 41 意图 #223 结束: done (写回 事实1 资产0 漏洞1)"}
{"seq":517,"ts":"2026-12-09T23:02:59Z","level":"info","tag":"planner","text":"[planner] task 41 规划中…(edge 触发)"}
{"seq":518,"ts":"2026-12-09T23:02:59Z","level":"info","tag":"planner","text":"[planner] task 41 判定目标达成: 所有 1 个目标均已 met（最后由 goal 222 触发）"}
```

`text` holds the whole line including `[tag]`. The screen removes the tag before showing the line.

```console
$ curl -s -N -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/logs/stream?since=516'
data: {"seq":517,"db_id":506,"ts":"2026-12-09T23:02:59Z","level":"info","tag":"planner","text":"[planner] task 41 规划中…(edge 触发)"}

data: {"seq":518,"db_id":507,"ts":"2026-12-09T23:02:59Z","level":"info","tag":"planner","text":"[planner] task 41 判定目标达成: 所有 1 个目标均已 met（最后由 goal 222 触发）"}

```

## What to know

- Almost all logs remain in the database's `server_logs` (the exceptions are those described above). As far as the source was searched, no process that deletes old lines was found. In the verification environment, the table grew to about 500 lines in roughly two and a half hours. In an environment that runs for a long time, the table grows large.
- The in-memory buffer holds the newest 3,000 lines. When you open the screen, up to 1,000 of the newest lines arrive from it together. The lines that the screen keeps are normally up to the newest 3,000, and up to 5,000 after you add older lines with "Load older logs". Lines before that are fetched with the API's `/api/logs/history`.
- Log lines can contain parts of the target's responses and of the agents' output. Anyone who is logged in can read them, on the screen and through the API.
- Standard error and the database hold nearly the same lines. If you already send `docker logs` to an external log platform, the "Logs" screen is enough as a check for emergencies.

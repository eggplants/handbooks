# Setting keys

Passing a key that does not exist to `PUT /api/settings` produced no error, and all the current settings came back. Even if you misspell a key, nothing tells you.

```console
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" \
    -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings -d '{"unknown_key":1}' \
    | jq -c '{workers,task_concurrency_limit}'
{"workers":3,"task_concurrency_limit":5}
```

Most of the values in "System settings" on the screen are read and written through this one route (the send key is kept only in the browser; the display language is kept in the browser and also written to `output_language`; and the Python path is also written by `POST /api/settings/python/detect`). There are 22 keys to read and 22 keys to write, but two of them differ: the search API keys. When reading, only whether a key has been saved (`brave_key_set`, `tavily_key_set`) is returned. When writing, you pass the values in `brave_search_api_key` and `tavily_search_api_key`. If you omit one or pass `null`, the saved key does not change, and if you pass an empty string, it is erased. The response is the whole set of settings, the same as with `GET`. Only the keys you passed change (the exception is the limit on concurrent runs, described below).

Explanations for each card on the screen are in [System settings: global defaults](../system/settings.md).

## List of keys

"Default" is the value when nothing is saved in the database, confirmed in the source. "Takes effect" is when a change starts to work after you save it.

| Key | Default | Takes effect | What it does |
|---|---|---|---|
| `output_language` | `en`; the value of `ARTEX_LANG` if it is set, otherwise the `language` in `config.json` | Immediately | The language of the screen and of the agents' reports, summaries, and replies: `en`, `ko`, `zh`, or `es` |
| `traffic_capture` | `false` | When the agents are recreated | Records traffic |
| `agent_traffic_binding` | `false` | From the next round | When a finding is registered, ties the recorded traffic to it automatically |
| `llm_record` | `false` | Immediately | Records LLM requests and responses |
| `web_search_enabled` | `false` | When the agents are recreated | The master switch for web search |
| `web_search_backend` | `ddgs` | When the agents are recreated | The search source: `ddgs`, `brave-free`, `tavily`, or `deepseek`. It is not validated when saved |
| `brave_key_set` | `false` | None | Whether a Brave key has been saved. Read-only |
| `tavily_key_set` | `false` | None | Whether a Tavily key has been saved. Read-only |
| `web_search_proxy` | Empty | When the agents are recreated | A proxy for the search traffic only: `http`, `https`, or `socks5` |
| `global_proxy` | Empty | When the agents are recreated | A proxy for the egress of all agents. If empty, the agents connect directly. An invalid value gives 400 |
| `python_interpreter` | Empty; at startup ARTEX fills in the Python it finds | From the next script run | The path of the Python that `script`-type custom tools use. If it stays empty, ARTEX only searches for one on each run and does not save it. `POST /api/settings/python/detect` searches and saves it |
| `workers` | `3` | From the next task that starts | The number of workers to run in one task. At least 1 |
| `task_concurrency_enabled` | `false` | Immediately | Limits the number of tasks that run at the same time |
| `task_concurrency_limit` | `5` | Immediately | The upper limit on tasks that run at the same time. Works only when the switch is on |
| `llm_pool_enabled` | `false` | When the agents are recreated | LLM rotation (failover) |
| `llm_pool_bind_fallback` | `false` | When the agents are recreated | Returns to the pool also when the assigned profile fails. Works only when the pool is on |
| `constraints_inject_planner` | `true` | From the next round | Adds the task's constraints to the planner's prompt |
| `constraints_inject_worker` | `true` | From the next round | Adds the task's constraints to the worker's prompt |
| `noa_compaction` | `false` | From the next run that starts | An experimental feature. Conversation compaction by a model |
| `notify_enabled` | `true` | Immediately | The overall switch for notifications |
| `notify_public_base_url` | Empty | Immediately | The external address of the link to the screen that goes into the body of a notification. Start it with `http://` or `https://`. A trailing `/` is trimmed |
| `notify_digest_interval_min` | `30` | Immediately | The interval (in minutes) at which notifications are sent together. 1 to 1440 |

When you save a setting marked "When the agents are recreated", ARTEX recreates the agents automatically, provided that an LLM setting is enabled.

## Input validation

The responses to values outside the range were checked on a real system.

| Value passed | Response |
|---|---|
| `{"workers":0}` | `{"error":"워크 에이전트 수는 1 이상이어야 합니다"}`. It comes out in the original Korean, untranslated. It means that the number of workers must be at least 1 |
| `{"notify_digest_interval_min":0}` and `1441` | `{"error":"The summary interval must be between 1 and 1440 minutes"}` |
| `{"notify_public_base_url":"ftp://example.com"}` | `{"error":"The link base address must start with http:// or https://"}` |
| `{"output_language":"ja"}` | `{"error":"Unsupported language (must be one of en·ko·zh·es)"}` |
| `{"task_concurrency_limit":0}` (switch on) | No error, and the value becomes `5` |
| A key that does not exist | No error, and it is ignored |

`output_language` has no Japanese among its values. Neither the text on the screen nor the language of the agents' reports can be Japanese ([System settings: global defaults](../system/settings.md)).

The limit on concurrent runs has a quirk. While the switch is off, `task_concurrency_limit` returns `5` regardless of the value saved. When a limit was set, the switch turned off, and the switch then turned back on without specifying a limit, the value went back to `5`, not to the previous value.

## What to know

- Reading and writing are done mainly with `GET /api/settings` and `PUT /api/settings` (there is also `POST /api/settings/python/detect`, which searches for the Python path and saves it). Only the keys you pass change, with one exception: sending only `task_concurrency_enabled` set to `true` overwrites the saved `task_concurrency_limit` with `5` (the quirk of the limit on concurrent runs, above). The response is the whole set of settings.
- A key that does not exist is ignored without an error. After saving, check with `GET`.
- The defaults of `traffic_capture` and `llm_record` are off. If you want the LLM record or the traffic record, turn them on.
- The keys cannot be read back. You can only learn whether they have been saved.
- Error messages are translated into the server's output language, but those that are not in the translation table come out as they are in the source. The `workers` error is an example: it comes out in Korean.

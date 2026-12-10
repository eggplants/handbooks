# LLM profiles: a connection per model

A red "Circuit tripped · 1s" appeared on the stub-broken card. It is a mark that ARTEX has decided not to use this profile for the time being and has removed it from the switching candidates. The other card has a lit star and a green "Healthy".

![The LLM page. The stub-primary card on the left has a lit star and shows Healthy. The stub-broken card on the right shows a red Circuit tripped · 1s](../images/screen-llm-tripped.png)

The steps to register the first profile are in [LLM: register a model connection](../basics/llm.md). This page explains the fields that were not covered there, how to read the cards, and the API.

## How to read a card

The top row of a card holds, from the left, the star that shows whether the profile is active, the name, the format (such as `OPENAI`), and the status badge. The next row is the model name, and below it are the hint for the end of the key and the rate limit (`0/s · 0/min`). The button on the bottom row is "Active" if the profile is active and "Set active" otherwise, and on the right is the trash. Press the card, and the editing sheet opens.

There are four status badges.

| Badge | Meaning |
|---|---|
| Healthy | No problem |
| Degraded · N failures | N failures in a row. It has not been cut off yet |
| Circuit tripped · remaining time | After continued failures, ARTEX cut it off. For the remaining time, it is removed from the switching candidates |
| No key | The API key is empty, so it cannot be called |

The behavior of Circuit tripped is explained in [Pool, retries, and rate limits](pool.md).

## The remaining fields of the registration screen

The sheet that opens with "New" has the following fields besides Name, Format, Model, Base URL, and API Key. The fields lower in the sheet are listed here too.

![The upper two-thirds of the New model profile sheet. The fields Proxy, Custom session header, API Key, the rate limits and context window, Rotation priority, Exclude from rotation, and Streaming output line up, and below them are the Test connection and Create buttons](../images/screen-llm-new-profile.png)

| Field | Meaning |
|---|---|
| Proxy (optional) | A proxy that only this connection goes through. `http`, `https`, and `socks5` can be used. You can write a user name and password as in `socks5://user:pass@host:port` (URL-encode special characters). If empty, ARTEX connects directly. Traffic to targets does not go through this proxy |
| Custom session header (optional) | Attaches an HTTP header with the name you enter to every request. The value is the ID of the session that made the call, a string such as `conv-12` for chat and `exp3-worker-i87` for a worker. This field is for gateways that decide prompt caching or routing by session ID |
| Rate limit per second, Rate limit per minute | An upper limit on the number of calls. 0 means unlimited. All agents that use the same profile share it |
| Context window (K) | Enter, in thousands, the number of tokens the model can handle at once. 0 means 200K, values below 32 are raised to 32, and the maximum is 1000 (one million). If you enter too large a value, conversation compaction never starts |
| Rotation priority | The larger it is, the earlier the profile is chosen. The active profile always comes first, regardless of this value. Profiles with the same value take turns at the front |
| Exclude from rotation | If turned on, the profile is not used as a switching target. It can still be used when an agent or task specifies it by name. One use is to reserve an expensive profile for a specific agent |
| Streaming output · streaming | On by default. It works by streaming, and you can see progress and token counts while it runs. If you turn it off, it uses non-streaming (`stream: false`), and the response returns all at once. This works around gateways with a broken SSE implementation (empty frames, frames without a thinking field), but you can no longer see progress while it runs |
| Output cap · max tokens | The upper limit on the number of tokens generated in one response, attached to every request. If it is 0 (the default), ARTEX does not send this field and leaves it to the server's default. It is separate from "Context window", which is the model's total capacity |
| Cap field name | The name of the field that holds the limit: `max_tokens` (the default) or `max_completion_tokens`. OpenAI's reasoning models (the o series and GPT-5) accept only `max_completion_tokens`. You can choose it only with the OpenAI format. The Anthropic format is fixed to `max_tokens` and the Responses API to `max_output_tokens` |
| Thinking switch · thinking.type | Choose from `Don't send (default)`, `Off`, and `On`. It decides whether the thinking field is sent. For a model that does not support this field, such as MiniMax, set it to not send. It is independent of the next field |
| Reasoning effort · reasoning_effort | OpenAI's `reasoning_effort` and Anthropic's `output_config.effort`. Some interfaces have no thinking field and enable reasoning with effort alone, so it can be set independently (`low`, `medium`, `high`, `xhigh`, `max`) |

In "Retry override" at the end of the sheet, you can override, for this profile only, the connection retry, the empty-response retry, and the same-provider safe-window retry. If a field is empty, the global value applies. If you enter -1 for the count, retries of that layer are stopped. If you enter an interval, it is fixed instead of exponential. The breaker and the intent rerun exist once per process, so you can change them only on the global settings screen.

## Connection test and model list

"Test connection" calls the API's `POST /api/llm/test`. If it connects, the elapsed time and a short reply from the model come back.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/llm/test \
    -d '{"provider":"openai","model":"stub-model","base_url":"http://llm:9000/v1","api_key":"stub-key","streaming":false}'
{"latency_ms":2,"model":"stub-model","ok":true,"reply":"stub: acknowledged"}
```

If it does not connect, the other side's response goes into `error` as it is. With a stub destination that always returns 402, it looked like this.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/llm/test \
    -d '{"provider":"openai","model":"stub-model","base_url":"http://llm:9000/fail402/v1","api_key":"stub-key","streaming":false}'
{"error":"openai: status 402: {\"error\": {\"message\": \"stub: forced failure 402\", \"type\": \"stub_error\"}}","ok":false}
```

Pass the format name as `provider`. If you write `format`, it is not read, and the test runs as `anthropic`. In the verification, when `format` was passed, `anthropic: status 404` came back. To test a saved profile, pass `profile_id` and leave `api_key` empty, and the saved key is used.

The refresh button at the right of the Model field calls `POST /api/llm/models`. Pass the same `provider` (`openai` or `anthropic`), `base_url`, and `api_key`, and a list of model names comes back.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/llm/models \
    -d '{"provider":"openai","base_url":"http://llm:9000/v1","api_key":"stub-key"}'
{"models":["stub-model"],"ok":true}
```

## Work with profiles through the API

| Operation | Route |
|---|---|
| List | `GET /api/llm/profiles` |
| Create and update | `POST /api/llm/profiles` |
| Delete | `DELETE /api/llm/profiles/{id}` |
| Activate | `POST /api/llm/profiles/active` with `{"id":1}` |

The body for creating a profile uses the same field names that you can read in the list, plus `api_key`. The response contains the number of the profile that was created.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/llm/profiles \
    -d '{"name":"doc-sample","format":"openai","model":"stub-model","base_url":"http://llm:9000/v1","api_key":"stub-key-sample","priority":1,"rate_per_minute":30,"context_window_k":128,"max_tokens":4096,"max_tokens_field":"max_completion_tokens","thinking_type":"disabled","reasoning_effort":"low"}'
{"id":3}
```

The list does not show `api_key`. It returns only the hint for the end of the key (`api_key_hint`). Fields you did not write get default values. This profile, for which `streaming` was left out, got `true`.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/llm/profiles \
    | jq -c '.profiles[] | select(.name=="doc-sample")'
{"id":"3","name":"doc-sample","format":"openai","base_url":"http://llm:9000/v1","model":"stub-model","api_key_hint":"…mple","rate_per_second":0,"rate_per_minute":30,"context_window_k":128,"thinking_type":"disabled","reasoning_effort":"low","is_default":false,"priority":1,"pool_exclude":false,"streaming":true,"max_tokens":4096,"max_tokens_field":"max_completion_tokens","session_header_key":"","retry":{"connect":{"attempts":0,"interval_ms":0},"empty":{"attempts":0,"interval_ms":0},"stream":{"attempts":0,"interval_ms":0}}}
```

`is_default` is the mark of the active profile. You cannot delete the active profile.

```console
$ curl -s -X DELETE -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/llm/profiles/1
{"error":"The currently active LLM configuration cannot be deleted. Activate a different configuration first"}
```

## Assign them to tasks and agents

Only one profile is active globally, but you can make each task or agent use a different one. For every call, the profile to use is decided in this order.

1. The profile bound to the agent (`agent_binding`).
2. The ordered list of profiles specified for the task (`task_chain`).
3. The active profile (`global_profile`).
4. The setting passed in through environment variables (`environment`).

The agent binding and the active profile move on to the next candidate when they are unusable (the key is empty or the settings are invalid). A task's list returns its own result even when it is unusable. When a profile in the list fails with quota or balance exhaustion (402 and similar), however, it moves on to the next profile (shown as "Backup"; from reading the source).

At the top of the task screen, there is a "Follow default configuration" button. Press it, and the "Task LLM configuration chain" popover opens, and you can add profiles from the search field. If you specify no profile at all, the task follows the agent binding or the active profile. A change takes effect from the next LLM call.

![The Task LLM configuration chain popover. It has a field for searching for and adding LLM profiles, and Close and Save buttons](../images/screen-task-llm-chain.png)

When you create a task, pass `llm_profile_ids` (an ordered list) or `llm_profile_id` (a single one). After creating it, change it by passing `llm_profile_ids` and `active_llm_profile_id` to `PUT /api/tasks/{id}/llm`. Which profile is in use now can be read from `GET /api/tasks/{id}/llm/resolution`.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/tasks/31/llm/resolution | jq -c .worker
{"profile_id":1,"name":"stub-primary","format":"openai","model":"stub-model","source":"global_profile","available":true}
```

The response returns the `source` and whether it is usable (`available`) for each of the three roles, `mainagent`, `planner`, and `worker`. In this example, there is neither a binding nor a list, so the active profile was chosen and `source` became `global_profile`.

## What to know

- A newly created profile does not become active automatically. If you save the active profile again, the change reaches the agents from the next call, without a restart.
- The API key goes into the database as a plain string. The screen and the API return only the hint for the end of the key.
- If you fill in "Custom session header", the session ID is passed as it is to the provider's gateway.

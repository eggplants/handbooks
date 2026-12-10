# Pool, retries, and rate limits

If the active profile keeps returning 402, the task stays `running` and does not move forward. If you switch the active profile to a different one, it starts moving again without anything else. Rotation is the mechanism that has ARTEX do this switching in your place.

## By default, it does not switch

Rotation is off by default. While it is off, only the active profile is used, and a failure stays a failure (a task's own LLM list is a separate mechanism and works even when rotation is off; described later). If no answer comes even after the five layers of retries (described later) are used up, the task does not move forward.

## Turn rotation on

Open "Rotation settings" at the top right of the [LLM](README.md) page and turn on "Enable rotation". With the API, pass `{"llm_pool_enabled":true}` to `PUT /api/settings`.

![The LLM rotation · failover sheet. Enable rotation is on, and below it are the setting to switch even when a pinned model fails and the Rotation order list](../images/screen-llm-rotation.png)

The switching targets of rotation are the other profiles that have an API key. Without at least two profiles that have keys, nothing switches (from reading the source). When it is on, an agent that does not specify a model switches automatically to the next profile when the current one becomes unusable (an insufficient balance, an expired key, a rate limit, or a service error). The order is as follows.

- The active profile is always first.
- The rest follow in descending order of each profile's "Rotation priority". Those with the same value take turns at the front.
- Profiles with "Exclude from rotation" turned on do not become switching targets.
- Profiles whose context window cannot hold the current request are skipped.
- When a profile is bound to an agent, or a profile is chosen in a chat, it does not take part in rotation.

If you want to switch even when the specified profile fails, turn on "Fall back even when a pinned model fails" (`llm_pool_bind_fallback`). When it is on, a profile bound to an agent and a profile chosen in a chat fall back to rotation when they fail. By default, only those profiles are used, and a failure stays a failure. The setting has no effect on a profile specified for a task. A task's list (Task LLM configuration chain) is a separate mechanism: when a profile fails with quota or balance exhaustion (402 and similar; 429, 401, 403, and 5xx do not count), the task moves on to the next profile in the list whatever the rotation settings (shown as "Backup"; from reading the source).

## How the switch looks

The active profile was set to stub-broken, which always returns 402, and then a task was run. The rotation order is stub-broken, then stub-primary.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/llm/pool \
    | jq -c '{enabled,bind_fallback,chain:[.chain[]|{name,active,state,fails,trips,cooldown_secs}]}'
{"enabled":true,"bind_fallback":false,"chain":[{"name":"stub-broken","active":true,"state":"tripped","fails":0,"trips":1,"cooldown_secs":35},{"name":"stub-primary","active":false,"state":"ok","fails":0,"trips":0,"cooldown_secs":0}]}
```

stub-broken became `tripped` (cut off), with 35 seconds of waiting time remaining. The task continued on stub-primary and ended as `done`. The ARTEX log keeps a record of this switch.

```console
$ docker logs artex 2>&1 | grep -a llmpool | tail -4
2026/12/09 22:34:15 [llmpool] LLM 轮询已启用，链路(2): [stub-primary/stub-model stub-broken/stub-model]
2026/12/09 22:34:15 [llmpool] LLM 轮询已启用，链路(2): [stub-broken/stub-model stub-primary/stub-model]
2026/12/09 22:34:15 [llmpool] 配置 "stub-broken"(stub-model) 已熔断：openai: status 402: {"error": {"message": "stub: forced failure 402", "type": "stub_error"}}
2026/12/09 22:34:15 [llmpool] LLM 故障转移："stub-broken"(stub-model) → "stub-primary"(stub-model)，原因：openai: status 402: {"error": {"message": "stub: forced failure 402", "type": "stub_error"}}
```

The log is in Chinese. The top two lines record that rotation was enabled and that the active profile was switched, so the order was rebuilt, and the head of it changed to `stub-broken`. The third line says "configuration stub-broken was cut off", and the fourth says "failed over from stub-broken to stub-primary, for the following reason".

## Rules for cutting off

When failures continue, a profile is cut off temporarily. During the waiting time, rotation skips that profile.

- Transient failures (429, 5xx, network errors) are counted as consecutive, and the profile is cut off when the count reaches the threshold (3 by default). Until then, the card shows "Degraded · N failures".
- Definite failures are cut off immediately, without waiting for the threshold. They are an insufficient balance (402), an expired key (401, 403), and a missing model (404).
- Even one success resets the failure count to 0. A profile that is only occasionally in bad shape does not build up bit by bit to a cut-off.
- The waiting time grows with each cut-off: 1 minute, 5 minutes, 30 minutes.
- The state is stored in the database. It remains even if you restart ARTEX.

If you want to bring a profile back before the waiting time ends, use "Rotation order" in "Rotation settings". If any profile is cut off, a "Recover all" button and a refresh icon for each profile ("Recover now") appear. Both release the breaker and try that profile on the next call. With the API, pass `{"id":2}` (that profile only) or `{}` (all) to `POST /api/llm/pool/reset`. The response is the pool's state, the same as `GET /api/llm/pool`. If you omit the body, `{"error":"EOF"}` is returned.

## Five layers of retries

A failure of one call passes through five layers in order, from the inside out. The turn of an outer layer comes only after the inner layer is exhausted, so the counts multiply. If you set everything to the maximum, one stumble becomes dozens of requests.

![The Retry & backoff tab. Cards for the five layers line up, each with a field for the condition under which it works, the count, and the interval](../images/screen-llm-retry.png)

| Layer | When it works | Default count | Interval |
|---|---|---|---|
| Connection retry | A failure before a 200 is received. Connection reset, read or write timeout, DNS failure, HTTP 408, 429, 500, 502, 503, 504 | 3 | 0.5 s, 1 s, 2 s, exponential (capped at 8 s) |
| Empty-response retry | OpenAI format only. When HTTP is 200 and `finish_reason` is normal but the body is entirely empty (for example, empty frames from a gateway). Empty responses cut off by `max_tokens` are excluded | 2 | 0.5 s, 1 s, 2 s, exponential (capped at 8 s) |
| Same-provider safe-window retry | When the stream is cut off after it starts (after a 200 is received) and before any token has been passed to the caller | 2 | 0.5 s, 1 s, exponential (capped at 4 s) |
| Rotation circuit breaker | When transient failures reach the threshold consecutively. Definite failures immediately | 3 in a row | 1 minute, 5 minutes, 30 minutes |
| Intent re-run | When the inner layers are exhausted, or the stream is cut off after output has started to be passed, and the worker ends with `model_error`. It redoes the whole intent from the beginning | 2 | Fixed at 3 seconds |

Each layer also has cases where it does not work.

- Connection retry treats 400, 401, 403, 404, 413, 422, and so on as definite refusals and does not retry.
- Safe-window retry does not retry on quota exhaustion (402, `insufficient_quota`), context overflow (413, context length), or definite refusals.
- Intent re-run does not retry a quota exhaustion that the task's LLM list has already handled. It does retry a 402 returned by the active profile (twice, 3 seconds apart; according to the source). When the task enters the paused, stopped, or wrap-up stage, it gives way without waiting.

You change counts and intervals in the "Retry & backoff" tab. An empty field is the default, and `-1` means the layer is not used (for the breaker, it does not cut off on transient failures). "Reset all to defaults" returns everything to the defaults. A save takes effect immediately. A call that is already in progress, however, keeps the old values.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/llm/retry-policy
{"connect":{"attempts":0,"interval_ms":0},"empty":{"attempts":0,"interval_ms":0},"stream":{"attempts":0,"interval_ms":0},"breaker":{"attempts":0,"interval_ms":0},"intent":{"attempts":0,"interval_ms":0}}
```

All 0 means that the defaults are in use. To change them, send a body of the same shape with `POST /api/llm/retry-policy`.

## Rate limits

A profile's "Rate limit per second" and "Rate limit per minute" are shared by all the agents that use that profile, and they divide the number of calls among them. 0 means unlimited. Several workers use the same key, so entering a value close to the provider's rate limit helps you avoid a run of 429s. This book's test environment was against a stub, so how this limit actually works was not checked by running it.

## What to know

- Rotation switches only calls that do not specify a model. A profile bound to an agent and a profile chosen in a chat stay a failure when they fail, unless you turn on "Fall back even when a pinned model fails". A task's list is separate: on quota exhaustion, it moves on to the next profile in the list.
- When it switches, the provider changes. The same is true when a task moves along its list. Put into the rotation and into a task's list only the parties that you may send information about targets to. You can also keep a profile out of the rotation with "Exclude from rotation".
- The logs of cut-offs and failovers are in Chinese. How to read logs is in [Logs: read the server log](../system/logs.md).

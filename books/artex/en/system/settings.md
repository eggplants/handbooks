# System settings: global defaults

The switches here fall into three groups: those that take effect as soon as you press them, those that take effect from the next run that starts, and those that take effect after the agents are recreated. The cards look alike on the same screen, yet they take effect differently. If you know in advance what takes effect when, you will not be at a loss when you touch a switch in the middle of a running task.

Open "System settings" in the sidebar, and the cards line up in two columns. Most setting values can be read with `GET /api/settings` and written with `PUT /api/settings`. The Brave and Tavily keys can only be written and not read back (only whether they are saved is returned). The send key is kept only in the browser and does not go through the API. The display language is kept in the browser and also written to `output_language`. The values in the verification environment were as follows.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/settings | jq -c .
{"agent_traffic_binding":false,"brave_key_set":false,"constraints_inject_planner":true,"constraints_inject_worker":true,"global_proxy":"","llm_pool_bind_fallback":false,"llm_pool_enabled":false,"llm_record":true,"noa_compaction":false,"notify_digest_interval_min":30,"notify_enabled":true,"notify_public_base_url":"","output_language":"en","python_interpreter":"/usr/local/bin/python3","task_concurrency_enabled":false,"task_concurrency_limit":5,"tavily_key_set":false,"traffic_capture":true,"web_search_backend":"ddgs","web_search_enabled":false,"web_search_proxy":"","workers":3}
```

The meaning of each key is collected in [Setting keys](../appendix/settings.md). This page explains, in the order of the cards on the screen, what each one decides.

## When it takes effect

Reading from the comments in the source and the screen's descriptions, a change takes effect in one of three ways.

| How it takes effect | Settings |
|---|---|
| Right after saving (from the next read) | Injection of behavior constraints, the three notification settings, the display language, `llm_record`, and the limit on concurrent tasks |
| From runs or tasks that start later | The experimental `noa_compaction` (read once per run), the number of workers (from the next task that starts), and automatic traffic binding (from the next round) |
| After the agents are recreated | Traffic recording, the global proxy, web search, and LLM rotation |

Even for "recreate", the operation on the screen is the same: you just press save. If an LLM configuration is enabled, ARTEX recreates the agents automatically.

## Version and Updates

The current version and the way ARTEX runs (Docker or a standalone program) appear here. Checking for updates, running an update, and rolling back to the previous version are in this card as well.

![The Version and Updates card. Current version shows 0.3.15-global.1 with badges for linux/amd64 and Docker, and below them are a red error saying it could not connect to GitHub and the Check for updates and Update now buttons](../images/screen-settings-update.png)

The red error appeared because the verification environment could not reach the outside. This update mechanism cannot be used as it is in the global edition. The reason and the actual update procedure are explained in [Updating: self-update and rollback](../ops/update.md).

## Traffic Capture

When it is on, the HTTP traffic of the commands that workers run passes through the recording proxy and is saved (according to the source, the same settings are also passed to the browser tools). Commands that ignore the environment variables, and traffic that is not HTTP, are not recorded ([Traffic: record traffic as evidence](../results/traffic.md)). At the same time, the three tools `traffic_search`, `traffic_get`, and `traffic_blob` and the proxy settings are handed to the agents, and the prompts get an explanation of the proxy. While it is off (the default), traffic is not recorded, and neither the proxy settings nor the traffic tools are handed to the agents. The prompts contain no sentences about the proxy either. Switching it recreates the agents.

How to read and use the records is explained in [Traffic: record traffic as evidence](../results/traffic.md).

![The left column of System settings. From the top, the cards Traffic Capture (on), Automatic Agent Traffic Binding (off), and Global Proxy (not set) line up](../images/screen-settings-traffic.png)

## Automatic Agent Traffic Binding

This is off by default. When it is on, the reporter agent that runs when a finding is registered matches the recorded HTTP requests and responses, ties the related traffic to the finding, and then writes the report. It examines packets and makes extra tool calls, so it uses more tokens. When the traffic is TCP, when packets were not recorded, or when there is no matching traffic, the report can still be written as usual. The setting does not affect traffic recording, tying traffic by hand, or viewing saved evidence. It takes effect for agents from the next round, and when you turn it off, new automatic bindings are refused immediately.

This book did not run the automatic binding.

## Global Proxy

Traffic to the destinations of all agents goes out through this proxy (to hide the source IP, or to use a relay server). `http`, `https`, and `socks5` can be used, and you can attach authentication with `user:pass@`. If it is empty, connections are direct.

When traffic recording is on, this proxy becomes the upstream of the recording proxy. Traffic is saved first and then goes out through this proxy. When recording is off, the setting is passed directly to the agents' bash and WebFetch as environment variables. It is independent of the web search proxy and the LLM proxy.

The screen shows a notice. With recording off, whether `socks5` works depends on whether command-line tools read `ALL_PROXY`. `curl` reads it, but some tools do not. If you mainly use `socks5`, turn recording on. On that path the MITM proxy makes the connections itself, so it takes effect reliably even if the tool does not notice.

A wrong value is refused at save time. The error sentences are in Chinese.

```console
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings -d '{"global_proxy":"ftp://x"}'
{"error":"不支持的代理协议 \"ftp\"(用 http、https 或 socks5)"}
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings -d '{"global_proxy":"nonsense"}'
{"error":"代理 \"nonsense\" 缺少协议(用 http://、https:// 或 socks5://)"}
```

They mean "unsupported proxy protocol `ftp` (use `http`, `https`, or `socks5`)" and "proxy `nonsense` has no protocol". The verification environment cannot reach the outside, so behavior through a real proxy was not tried.

## Behavior Constraint Injection

This adds the task's "Behavior Constraints" (the permitted and prohibited items) to the agents' system prompts. Sentences that narrow the scope of exploration, such as "try only the current port" and "do not brute-force", reach the agents. For each of the planner and the worker, you can choose whether to turn injection on. Both are on by default. It takes effect from the next round after you save, and the agents do not have to be recreated. If you turn it off, that agent no longer sees the constraints.

How to write constraints is explained in [Creating a task: goals, scope, constraints](../tasks/create.md).

## Experimental Features

This is under validation and is off by default. The only item now is "noa context compression". In it, the model compresses a long conversation history directly (norma v0.4.0). When it is on, four kinds of sessions, the planner, the worker, the main agent, and the conversation, hand their context to noa instead of using the built-in compression. The raw output of the compression is left in `noa/<session ID>/` under the data directory and can be checked later. It is not placed in the task's working directory. It is read only once per run, so it takes effect from runs that start later. The screen's description says that it can affect the agents' behavior and stability, and asks you to turn it on only after you understand the effects.

## Web Search

This card holds the master switch that decides whether agents can use `web_search`, and the settings for the search source. Only while the master switch is on can you turn `web_search` on individually in each agent's settings ("Web search" in Agents). What it returns is only titles, links, and summaries, and it does not fetch the body. Fetching the body is the job of WebFetch.

![The right column of System settings. From the top, the cards Web Search (off), the Python interpreter under Custom scripts, the Worker agent count under Task parallelism, and Display language line up](../images/screen-settings-misc.png)

You choose the search source from four.

| Source | Key | Notes |
|---|---|---|
| DuckDuckGo (`ddgs`) | Not needed | The default. Free |
| Brave | Brave Search API Key | The free tier is about 2,000 calls a month. The search tool does not turn on until you save the key |
| Tavily | Tavily Search API Key | The search tool does not turn on until you save the key |
| DeepSeek (official) | None | Uses the active LLM configuration as it is |

Choosing DeepSeek has conditions. Only official DeepSeek models can be used, and the LLM configuration must be in the `anthropic` format (an OpenAI-format endpoint does not support server-side search). Unlike the other sources, DeepSeek's server runs the search. Each search adds one extra model call and costs tokens. The search request does not go through the egress proxy described below and is not included in the traffic records. The screen does not check whether the conditions are met, so check them yourself.

"Egress proxy" is an independent proxy used only to reach the search destination. It has nothing to do with the MITM proxy that records traffic. Press "Search Test", and ARTEX searches for "test" once with the current settings (source, proxy, key) and checks whether it works. The API is `POST /api/settings/web-search/test`. In the verification environment, which cannot reach the outside, it failed as follows.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings/web-search/test -d '{}'
{"backend":"ddgs","error":"Post \"https://html.duckduckgo.com/html/\": dial tcp: lookup html.duckduckgo.com on 127.0.0.11:53: server misbehaving","ok":false}
```

`ddgs` sends a POST to `https://html.duckduckgo.com/html/`. The value of the search source is not validated at save time. Even `bing` entered in `web_search_backend` was accepted as it was. This book did not try the real operation of search.

## Custom scripts · Python interpreter

This is the Python interpreter used by custom tools of the `script` kind. ARTEX finds it automatically at startup (preferring `python3`) and saves it in the database. You may also pin the absolute path of a venv, or a specific version. If it is empty, the interpreter is found automatically at run time. "Detect again" searches again.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings/python/detect -d '{}'
{"python_interpreter":"/usr/local/bin/python3"}
```

The value is not validated at save time. A path that does not exist (`/nonexistent/python`) was accepted as it was. The error shows up when a `script` tool runs. The response of a trial run is below, and although the run failed, `is_error` stayed `false`.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom/test \
    -d '{"kind":"script","exec":{"code":"print(1)","timeout_ms":5000},"params":{}}'
{"is_error":false,"output":"\n[exit: fork/exec /nonexistent/python: no such file or directory]"}
```

## Task parallelism · Worker agent count

This is the number of workers run in parallel in one task. The default is 3, and the more you raise it, the more the task explores at the same time, and the more it consumes. A change takes effect from tasks that start afterwards. Running tasks do not change.

```console
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings -d '{"workers":0}'
{"error":"워크 에이전트 수는 1 이상이어야 합니다"}
```

The error is in Korean and means "the number of worker agents must be 1 or more". The limit on concurrent execution among tasks is decided not in this card but in "Concurrency settings" in the Tasks list ([Pause, resume, delete, and archive](../tasks/control.md)).

## Display language

This decides the language of the text on the screen, and of the reports, summaries, and chat replies that agents write. You do not need to press save, and it takes effect immediately. The choices are only four, `en`, `ko`, `zh`, and `es`, and there is no Japanese. The screen's language is saved only in this browser. If you change the browser or erase the site's data, you choose again. The language of the agents' output is saved on the server and is the same from any browser.

```console
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings -d '{"output_language":"ja"}'
{"error":"Unsupported language (must be one of en·ko·zh·es)"}
```

The output language is decided in the following order. According to the source, the value chosen on the screen (`output_language` in the `settings` table) has the highest priority, followed by the environment variable `ARTEX_LANG`, the `language` in `config.json`, and the default value. The language instruction is inserted into the agents' prompts. The content of the agents' reasoning (the Chinese prompts) does not change when you change the language. What changes is the sentences on the side that people read. The display of severity and status in notifications, and the names of severity and status that the server returns, follow the same language.

## Session input box send key

The Chat screen and the main agent's input box in the task detail share the send key. You choose between "Enter to send, Shift+Enter for newline" and "Ctrl+Enter to send, Enter for newline". You do not need to press save, and the choice is saved only in this browser. It is not synced to the account.

## What to know

- Many of the cards' descriptions touch on the agents' behavior. If you switch traffic recording, the global proxy, or web search in the middle of a running task, the agents are recreated, and the premises of the calls after that change.
- How values are validated differs by setting. The global proxy, the number of workers, and the output language are refused at save time. The search proxy, the Python path, and the search source are accepted as they are.
- The error sentences are a mix of Chinese, Korean, and English.

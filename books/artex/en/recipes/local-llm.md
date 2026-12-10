# Connect an OpenAI-compatible local model

Every judgment ARTEX makes goes through an LLM API. The target's responses and the information about assets that ARTEX found are passed to the model's provider as tool output. If you handle information that cannot be sent outside, the model also has to be kept on your own machine. The entrance for connecting a local model is OpenAI-compatible Chat Completions.

A caveat first: this book did not run a real local model server (such as Ollama, vLLM, or the llama.cpp server). An OpenAI-compatible stub ([Check the screens and the flow without a model](stub-llm.md)) was used to verify the connection. ARTEX's side was confirmed on the real system: how the URL is built, how the key is handled, the timeout of the connection test, and the size of the requests. For the model server's side, follow that software's documentation.

## What ARTEX requires of the other side

ARTEX appends `/chat/completions` to the end of the Base URL and sends a `POST`. To get the list of models, it appends `/models` and sends a `GET`. ARTEX does not add `/v1`. The paths that the stub received were as follows.

| The value entered in "Base URL" | The path the other side received |
|---|---|
| `http://llm:9000/v1` | `/v1/chat/completions` |
| `http://llm:9000/api` | `/api/chat/completions` |
| `http://llm:9000` | `/chat/completions` |

For a server that answers under `/v1`, enter up to `/v1` in "Base URL". If you forget it, `/chat/completions` returns 404.

One more requirement is that the model supports function calling (tool calling). ARTEX's requests put the tool definitions in `tools`, and the model returns calls in `tool_calls`. Registering goals, planning, and recording facts are all done by the agents through tool calls. With a model that does not support it, this mechanism does not work.

## The size of requests

The requests are bigger than you might expect. From the stub's record (`requests.jsonl`), the size of the first request sent by one task was measured for each role. It was the smallest kind of task, which reads one page of a target once. The number of characters is not the number of tokens.

| Role | Characters in messages | Number of tools | Characters in tool definitions |
|---|---|---|---|
| Splitting goals (goals) | About 2,800 | 3 | About 2,300 |
| Planning (planner) | About 7,300 | 40 | About 27,300 |
| Investigating (worker) | About 3,700 | 27 | About 21,700 |
| Writing the report (reporter) | About 4,400 | 23 | About 15,900 |

The planner's first request has about 35,000 characters in messages and tool definitions together. The system prompt alone is 5,400 characters, of which 2,952 were Chinese characters. How tokens are counted differs by model. Even so, a window of a few thousand tokens cannot hold even the first call. Expect well over 10,000 tokens and choose a model with room to spare. As the conversation goes on, the messages grow further.

In the profile's "Context window (K)", enter the model's actual window. If it stays at 0, it is treated as 200K, and for a model with a small window the server refuses the request before conversation compaction starts (the field is described in [LLM profiles: a connection per model](../llm/profiles.md)). Values below 32 are raised to 32 (32K), so for a model whose window is under 32K, compaction starts later than it should. There is no environment variable for this setting: with environment variables alone it is always 200K, so for a model with a small window, create a profile on the screen or through the API.

## Put the model on the same network

In a closed verification environment ([Build a closed lab with `docker network create --internal`](isolated-lab.md)), ARTEX cannot reach an external model's API. Make the model server a container on the same internal network too, and call it by the container's name. In this book's environment, the stub plays that role under the name `llm`.

```console
$ docker run -d --name artex --network artex-lab \
    -e ARTEX_LLM_PROVIDER=openai \
    -e ARTEX_LLM_BASE_URL=http://llm:9000/v1 \
    -e ARTEX_LLM_MODEL=stub-model \
    -e OPENAI_API_KEY=sk-stub-not-a-real-key \
    ...
```

When you switch to a real model, replace `llm` with the model server's container. Match the name, the port, and `ARTEX_LLM_MODEL` to what the server's documentation says. Fetching the model's weights needs outside communication. Fetch the weights outside the closed network, and hand them to the container on the closed network through a volume or in the image. This procedure was not run in this book.

If you connect to a model that runs on the host or on another machine, one route out of the closed network is created. What passes through that route is decided by the relay's settings. It changes the premise of the closed environment, so this book does not cover it.

## Notes on registering

Whether you use environment variables or "New model profile" on the screen, the values to enter are the same. For "Format", choose `OpenAI (Chat Completions)`.

**Do not leave "API Key" empty.** Even for a server that does not check keys, enter an arbitrary string. A profile with an empty key can be saved and enabled, but cannot be assigned to a task.

```console
$ jq -n '{description:"x", goal:"y", llm_profile_ids:[1]}' \
    | api -X POST $BASE/api/tasks -d @-
{"error":"LLM configuration #1 not found, or its API Key is not set"}
```

`api` is the function made in [Create a task from the API with `curl` and `jq`](api-task.md). Another profile with a string such as `local` entered could create a task with the same operation.

The connection test ("Test connection") is cut off at 30 seconds. When the test was pointed at a server that takes 40 seconds to answer, the following response came back after 30 seconds (`time` is bash's).

```console
$ TIMEFORMAT='%R s'
$ time jq -n '{provider:"openai", model:"m", base_url:"http://slow:9100/v1",
    api_key:"local", streaming:false}' | api -X POST $BASE/api/llm/test -d @-
{"error":"context deadline exceeded","ok":false}
30.008 s
```

The slow server was made by adding `time.sleep(40)` at the beginning of the stub's `do_POST`, changing the port to 9100, and running it as a container named `slow`.

With a server that loads the model on the first request, the first test can fail this way. Retry after the server has finished loading. Whether ARTEX has a timeout on its own side for the agents' actual calls was not checked in this book. It was only confirmed in the source that no overall timeout is set on the HTTP client.

The responses when it cannot connect were reproduced with the stub.

| Situation | Contents of `error` |
|---|---|
| The name cannot be resolved | `Post "http://ollama:11434/v1/chat/completions": dial tcp: lookup ollama on 127.0.0.11:53: server misbehaving` |
| The name resolves, but the port is closed | `Post "http://acme-shop:11434/v1/chat/completions": dial tcp 172.20.0.3:11434: connect: connection refused` |
| No answer within 30 seconds | `context deadline exceeded` |

If the name cannot be resolved, either the model's container is not on the same network as ARTEX, or the name is wrong. Check the connected containers with `docker network inspect artex-lab`.

## Limit concurrent requests

With ARTEX, the planning role, the investigating role (3 in parallel by default), and the report-writing role call the model at the same time. `workers=3` in the startup log is the number of investigating roles. If your local server cannot handle concurrent requests, there are two ways to cope.

- Reduce the number of workers. With "Task parallelism" in "System settings" (`workers` in the API), the change takes effect from the next task that starts.
- Limit the number of calls with the profile's "Rate limit per second" and "Rate limit per minute". They are shared by all the agents that use the same profile.

This book did not measure the effect of either.

## What to know

- ARTEX appends `/chat/completions` to the end of "Base URL". It does not add `/v1`.
- The other side must support function calling (tool calling).
- The first request alone has about 35,000 characters of messages and tool definitions together. A model with a small window cannot be used.
- Enter the model's actual window in "Context window (K)". Values below 32 are raised to 32, and there is no environment variable for this setting.
- Do not leave "API Key" empty, even for a server that needs no key.
- The connection test is cut off at 30 seconds.
- This book did not run a real local model server.

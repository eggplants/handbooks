# LLM: register a model connection

If you create a task in an ARTEX that has no LLM connection, the task stays at `created` and does not run. The log shows `[engine] no LLM provider configured — engine idle until set via /api/llm or env`. All of the agents' decisions rely on the LLM, so the engine waits until a model is set.

There are two ways to register a connection: pass it with environment variables at startup, or create a profile on the screen.

## Pass it with environment variables

Environment variables are handy when you set up servers automatically.

| Environment variable | Meaning |
|---|---|
| `ANTHROPIC_API_KEY` | Anthropic API key. If it is set, the format is `anthropic` |
| `OPENAI_API_KEY` | OpenAI API key. If `ANTHROPIC_API_KEY` is not set and this one is, the format is `openai` |
| `ARTEX_LLM_PROVIDER` | Sets the format. One of `anthropic`, `openai`, and `openai-responses` |
| `ARTEX_LLM_MODEL` | The model name. If empty, the default for each format is used (`claude-opus-4-8` for `anthropic`, `gpt-4o` for `openai`, `gpt-5` for `openai-responses`) |
| `ARTEX_LLM_BASE_URL` | The endpoint. Use it to point at another OpenAI-compatible service or at a model on your own machine |
| `ARTEX_LLM_PROXY` | A proxy for LLM traffic only. `http`, `https`, and `socks5` are supported. If empty, ARTEX connects directly and does not look at standard variables such as `HTTPS_PROXY` |
| `ARTEX_LLM_STREAM` | If set to `false`, streaming is not used |

If you write the key itself in the arguments of `docker run`, it stays in your shell history. If you leave out the value and write `-e ANTHROPIC_API_KEY`, the shell's environment variable is passed through as it is.

```console
$ docker run -d --name artex --network artex-net -p 127.0.0.1:8787:8787 \
    -e ARTEX_PG_DSN='postgres://artex:change-me@pg:5432/artex?sslmode=disable' \
    -e ANTHROPIC_API_KEY \
    -v "$PWD/data:/app/data" artex:0.3.15-global.1
```

In the examples in this book, instead of a real model, a stub that answers according to a fixed script sits at `http://llm:9000/v1`. It is passed in with `ARTEX_LLM_PROVIDER=openai`, `ARTEX_LLM_BASE_URL=http://llm:9000/v1`, `ARTEX_LLM_MODEL=stub-model`, `OPENAI_API_KEY` (a fake value), and `ARTEX_LLM_STREAM=false`. The stub does not answer streaming requests, so `ARTEX_LLM_STREAM=false` is needed.

A setting passed through environment variables does not appear as a profile on the LLM page of the screen, which shows "No model profiles yet". Even in this state, the agents run on the environment-variable setting.

## Register it on the screen

Open [LLM](../llm/README.md) in the sidebar and press "New" at the top right, and the "New model profile" sheet opens.

![The LLM page. Two profiles, stub-primary and stub-broken, appear as cards, and the star on stub-primary is lit](../images/screen-llm-profiles.png)

![The New model profile sheet. Fields such as Name, Format, Model, Base URL, Proxy, and API Key line up vertically](../images/screen-llm-new.png)

At a minimum, you fill in these four.

- Name: the name shown in the list. It only has to tell this profile apart from the others.
- Format: choose from `Anthropic`, `OpenAI (Chat Completions)`, and `OpenAI (Responses API)`.
- Model: the model name. If you press the refresh button at the right of the field, ARTEX fetches the model list from the API and you can pick from it.
- API Key: the key for the connection.

When you connect to an OpenAI-compatible service or a model on your own machine, also fill in "Base URL (optional)". The other fields are explained in [LLM profiles: a connection per model](../llm/profiles.md).

After filling these in, press "Test connection". ARTEX makes one short round trip, and if it connects, you see the elapsed time and the model name, as in `Connected · 3ms · stub-model`. If it does not connect, `Connection failed:` is followed by the other side's response. If the other side returns 402 when the balance is too low, a response beginning with `openai: status 402` appears as it is, so you can read the cause.

Once you have checked it, press "Create". A profile you create is not used automatically. Press "Set active" on its card, and the profile becomes active and the star on its card lights up. If you save an active profile again, the change reaches the agents immediately, without a restart. You cannot delete the active profile.

## Things to watch out for

The API key is stored as plain text in the `llm_profiles` table of PostgreSQL. The screen and the API return only the last few characters (a hint such as `…-key`). Database backups contain the key too, so treat their storage and handover like the key itself.

The tool output that the agents read is also sent to the LLM API. Responses from the target and information about the assets found are passed to the model's provider. In an environment that handles information that must not leave, use a model that runs on your own machine. How to connect one is in [Connect an OpenAI-compatible local model](../recipes/local-llm.md).

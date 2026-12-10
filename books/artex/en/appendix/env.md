# Environment variables

What you can pass with `docker run -e` can be found by counting the `os.Getenv` calls in the source. ARTEX itself reads 18 environment variables, and two of them are for internal use and for tests. To these are added the ones that the official Compose file and scripts read, and all of them are arranged by the situation in which they are used. "Default" in the tables is what happens when the variable is not passed.

## Needed to start

| Variable | What it does | Default and cautions |
|---|---|---|
| `ARTEX_PG_DSN` | The PostgreSQL connection string, in the form `postgres://USER:PASSWORD@HOST/DB?sslmode=disable` | There is no default destination. This variable has the highest priority, followed by `database.dsn` in `config.json` and then the items under `database`. If none of them exists, startup fails (according to a comment in the source) |

## First-time setup

| Variable | What it does | Default and cautions |
|---|---|---|
| `ARTEX_ADMIN_PASSWORD` | Sets the administrator's password without going through the first-setup screen. The user name is `ARTEX` | At least 8 characters. Read only when the password is not yet in the database. If it is too short, a warning is written to the log and the variable is ignored, and the setup-token method is used. The value is visible with `docker inspect`, so use it only in a throwaway verification environment |
| `ARTEX_SETUP_TOKEN` | Fixes the setup token that the first-setup screen asks for to this value | If empty, a random token is written to the log at every start. With this variable, the value is not written to the log |

How to set it on the screen is described in [First-time setup: set the administrator password](../basics/setup.md).

## Connecting to the LLM

A setting passed through environment variables does not appear on the screen as a profile ([LLM: register a model connection](../basics/llm.md)). The variables are read only once, at startup, and if an active profile with an API key exists, the profile takes precedence.

| Variable | What it does | Default and cautions |
|---|---|---|
| `ARTEX_LLM_PROVIDER` | The format: `anthropic`, `openai`, or `openai-responses` | If empty, it is decided from the key. With `ANTHROPIC_API_KEY` set, it is `anthropic`; without it but with `OPENAI_API_KEY` set, it is `openai`. If neither key is set, no LLM setting is created from the environment variables. Judging from the source, any other string is treated as the `anthropic` format |
| `ANTHROPIC_API_KEY` | The key for the `anthropic` format | None |
| `OPENAI_API_KEY` | The key for the `openai` and `openai-responses` formats | None. Do not leave it empty, even for a server that does not check keys ([Connect an OpenAI-compatible local model](../recipes/local-llm.md)) |
| `ARTEX_LLM_MODEL` | The model name | If empty, the default for each format: `claude-opus-4-8` for `anthropic`, `gpt-4o` for `openai`, and `gpt-5` for `openai-responses` |
| `ARTEX_LLM_BASE_URL` | The endpoint | Optional. Used to point at another OpenAI-compatible service or at a local model. For the OpenAI formats (`openai` and `openai-responses`), `/v1` is not added (`anthropic` appends `/v1/messages`) |
| `ARTEX_LLM_PROXY` | A proxy that only the traffic to the LLM goes through: `http`, `https`, or `socks5` | If empty, ARTEX connects directly. Standard variables such as `HTTPS_PROXY` are not looked at |
| `ARTEX_LLM_STREAM` | Switches streaming | The default is streaming. Any of `0`, `false`, `off`, and `no` turns it off. It has to be turned off for a peer that does not answer SSE, such as the stub ([Check the screens and the flow without a model](../recipes/stub-llm.md)) |

## Display, notifications, and others

| Variable | What it does | Default and cautions |
|---|---|---|
| `ARTEX_LANG` | The default output language: `en`, `ko`, `zh`, or `es` | `en`. "Display language" on the screen takes priority. The server's console log follows only this value (according to a comment in `.env.example`) |
| `ARTEX_CORS_ORIGINS` | The origins that CORS allows, separated by commas | If empty, only `http://localhost:5173` and `http://127.0.0.1:5173`. `*` allows every origin ([Restricting access: bind address and CORS](../ops/network.md)) |
| `ARTEX_CONFIG` | The path of `config.json` | If empty, ARTEX looks for `config.json` in the current directory and then for `config.json` next to the executable |
| `ARTEX_SKILL_DIR` | The skills directory | If empty, `skill_dir` in `config.json`; if that is absent too, `skills` next to the executable |
| `ARTEX_BTW_MAX_OUTPUT_TOKENS` | The upper limit (in tokens) of the output of a side question (`/btw`) | An integer from 256 to 32768. A value outside the range, or one that is not a number, is ignored. According to the documentation in the source, the default is 8192 |
| `ARTEX_NOTIFY_ALLOW_LOCAL` | With `1` or `true`, local and link-local addresses are allowed as notification destinations | Refused by default. Not tried in this book ([Notifications: tell the outside world about results](../extend/notify.md)) |

## What the official Compose file reads

The following variables are read not by ARTEX itself but by the official `docker-compose.yml`. Write them in `.env`.

The official `docker-compose.yml` passes only 11 environment variables to the `artex` container: `ARTEX_PG_DSN`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `ARTEX_LLM_PROVIDER`, `ARTEX_LLM_MODEL`, `ARTEX_LLM_BASE_URL`, `ARTEX_LLM_PROXY`, `ARTEX_SETUP_TOKEN`, `ARTEX_ADMIN_PASSWORD`, `ARTEX_CORS_ORIGINS`, and `ARTEX_LANG`. If you write any other variable in `.env`, such as `ARTEX_LLM_STREAM` or `ARTEX_NOTIFY_ALLOW_LOCAL`, it does not reach ARTEX unless you add it to `environment:` in `docker-compose.yml`.

| Variable | What it does | Default and cautions |
|---|---|---|
| `ARTEX_TAG` | The tag of the image to pull: `ghcr.io/jiwoochris/artex-global:<tag>` | `latest`. To pin a specific version, write a tag that starts with `v` |
| `ARTEX_BIND` | The host-side address on which port 8787 is published | `127.0.0.1`. Port 8788 is `127.0.0.1` regardless of this variable |
| `POSTGRES_USER`, `POSTGRES_DB` | The user name and the database name of the PostgreSQL container. `ARTEX_PG_DSN` is also assembled from them | Both are `artex` |
| `POSTGRES_PASSWORD` | The PostgreSQL password | Required. If it is not passed, Compose stops with an error |

## For internal use and tests

You do not set these yourself.

| Variable | What it does |
|---|---|
| `ARTEX_RESET_NEWPASS` | Used by `reset-password.sh` to hand the new password to SQL. It is set only while the script runs and is removed when it ends |
| `ARTEX_SELFUPDATE_SMOKE` | During an update, ARTEX sets this when it starts the new executable as a trial. A process started with it skips the update processing |
| `ARTEX_NOTIFY_BACKGROUND_DISABLED` | If set, the background process that delivers notifications is not started. It is a switch for integration tests |

## Build variables

Read by `build.sh`. This book did not run the build.

| Variable | What it does |
|---|---|
| `ARTEX_TARGET_OS`, `ARTEX_TARGET_ARCH` | The OS and the CPU type of a single target |
| `ARTEX_TARGETS` | Several targets, listed like `linux/amd64,windows/amd64` |
| `ARTEX_RELEASE` | With `1`, builds the default combinations (amd64 and arm64 for Linux and macOS, and amd64 for Windows). `--release` also makes zip files in addition |
| `ARTEX_BUILD_VERSION` | The version embedded in the binary and used in the name of the zip file |
| `ARTEX_OUTPUT`, `ARTEX_OUTPUT_DIR` | The output path and the default location (the default is `dist`) |
| `ARTEX_PACKAGE`, `ARTEX_PACKAGE_DIR` | With `1`, makes a zip for each target. The location of the zip files |
| `ARTEX_COMPRESS`, `ARTEX_UPX_ARGS` | How UPX is used (`off`, `auto`, or `required`) and its arguments (the default is `--best --lzma`) |
| `ARTEX_SKIP_FRONTEND`, `ARTEX_SKIP_NPM_CI` | Skip building the screen. Skip `npm ci` |
| `ARTEX_GOSUMDB` | Go's checksum database (the default is `sum.golang.org`) |

## What to know

- ARTEX itself reads 18 variables. Most of them are for starting up and for the LLM connection.
- `ARTEX_ADMIN_PASSWORD` works only on a start before the password is decided. Even if you change the value on a second start, the password does not change. To change it, use the procedure in [When you forget the password](../ops/password.md).
- The comment on `ARTEX_LANG` in `docker-compose.yml` says that the language is Korean if the variable is empty. The default in the source, the explanation in `.env.example`, and the actual value in the verification environment were all English.
- `ARTEX_CORS_ORIGINS=*` is not needed for the built-in screen. Set it only when you put the screen on another origin.
- `ARTEX_NOTIFY_ALLOW_LOCAL` allows local addresses as notification destinations. The error text for notifications points to this variable.

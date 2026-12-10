# Operating environment

To try ARTEX, one machine that runs Docker is enough. If you run ARTEX, PostgreSQL, and the target in separate containers, you do not need to install anything on the host.

## Supported OSes and CPUs

The release assets are named `artex-<version>-<OS>-<CPU>.zip`, and there are five of them. A checksum file, `SHA256SUMS`, comes with them.

| OS | CPU |
|---|---|
| Linux | amd64, arm64 |
| macOS | amd64, arm64 |
| Windows | amd64 |

The container image `ghcr.io/jiwoochris/artex-global` is published for both amd64 and arm64 with each release tag.

## What you need

What you need depends on how you run ARTEX.

| How you run it | What you need |
|---|---|
| In containers | Docker and Docker Compose. Compose starts PostgreSQL 16 |
| From the distributed binary | A PostgreSQL that you can connect to. Start ARTEX with `start.sh` (`start.bat` on Windows) |
| Built from source | Go 1.26.3 or later, Node.js, and npm |

Any browser that can open the screen will do. The screens in this book were checked in Chrome.

You need an LLM API whichever way you run ARTEX. It supports three formats: `anthropic` (Anthropic's Messages API), `openai` (the Chat Completions API), and `openai-responses` (the Responses API). With an OpenAI-compatible endpoint, it can also connect to a local model that you run yourself. The ARTEX server must be able to reach the URL of that API.

## Commands the workers use

Workers run commands such as `curl` and `nmap` on the machine that runs ARTEX. The official container image includes the following.

| Kind | What is included |
|---|---|
| Network checks | `curl`, `wget`, dnsutils such as `dig`, `ping`, `nc`, `telnet`, `whois`, `nmap` |
| Searching and processing | `rg` (ripgrep), `jq`, `git`, `unzip`, `vim` |
| Runtimes | Python 3.12, Node.js 20, Playwright, and Chromium |

When you run the distributed binary directly on the host, install on the host any commands that you want the workers to use. If a command is missing, the worker's attempt to run it fails.

## Ports

| Port | Purpose |
|---|---|
| 8787 | The screen and the API. By default it listens on 127.0.0.1 only |
| 8788 | The proxy that records traffic |
| 5432 | PostgreSQL. ARTEX connects to it |

The full list of ports is in [Ports and files](../appendix/ports-files.md).

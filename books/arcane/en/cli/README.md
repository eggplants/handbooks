# Operate with the CLI

You get called in the middle of the night, and you want to ask Arcane from your own terminal without opening a browser. The container list, the stopped projects, and the state of backups can all be fetched with `arcane-cli`. Many of this book's examples are also run with `arcane-cli` instead of taking screenshots.

`arcane-cli` is a client that calls the server's API and does not touch Docker. `generate` and `completion`, however, do not call the server. It is distributed separately from the server.

## Install it and connect

The GitHub releases have `tar.gz` files for Linux (`386`, `amd64`, `arm64`, `armv7`, and `riscv64`) and macOS (`arm64`), and packages for each distribution (deb, rpm, apk, and Arch's `pkg.tar.zst`) (confirmed in the 3.2.1 release's file list). From source, you can install it with `go install getarcane.dev/cli/v3@latest`. After installing, first set the server's URL and the authentication. You write the settings with the `config` commands. Here, `-c` points to a separate file so that the settings on hand are not broken.

```console
$ rm -f /tmp/demo.yml
$ arcane-cli -c /tmp/demo.yml config init
Created default config at /tmp/demo.yml
Update values with `arcane config set <key> <value>` or run `arcane auth login`.
$ arcane-cli -c /tmp/demo.yml config set server-url http://localhost:3552 api-key arc_exampleexampleexample1234
Set server_url = http://localhost:3552
Set api_key = arc_...1234

Configuration saved to /tmp/demo.yml
$ arcane-cli -c /tmp/demo.yml config show | head -9

  CLI configuration
  Config file        /tmp/demo.yml
  Auth file          /home/alice/.arcanecli/auth.json
  Server URL         http://localhost:3552
  API key            arc_...1234
  Federated audience (not set)
  Log level          info
  Update channel     (auto)
```

`config show` prints only the beginning and the end of the API key. Without `-c`, the configuration file is `~/.config/arcanecli.yml` (confirmed in the source). With `config path`, you can check which file is actually in use.

Authentication goes through one of the following.

- An API key: `arcane-cli config set api-key <key>`. You create the key in [Automate with API keys](../access/api-keys.md). Use this for automation
- OIDC device authorization: `arcane-cli auth login`. It authenticates with an external provider and puts a token in `~/.arcanecli/auth.json`. Not tested
- A JWT: `arcane-cli config set jwt-token <token>`. You pass the token obtained at login as it is (not tested)

You can check with `doctor` whether the settings are complete and whether the server is reachable.

```console
$ arcane-cli -c /tmp/demo.yml doctor

  Arcane CLI Diagnostics

┌────────────────┬────────┬────────────────────────┐
│ CHECK          │ STATUS │ DETAILS                │
├────────────────┼────────┼────────────────────────┤
│ config_path    │ ok     │ /tmp/demo.yml          │
│ server_url     │ ok     │ http://localhost:3552  │
│ agent          │ ok     │ all                    │
│ auth           │ ok     │ credentials configured │
│ api_connection │ ok     │ connected              │
└────────────────┴────────┴────────────────────────┘

  ✓ Doctor checks passed
$ arcane-cli version

  Arcane CLI
  Version            3.2.1
  Revision           e48ad82dc0ff0531e909bf86006a251b4112b416

  Arcane Server
  Version            v3.2.1
  Revision           e48ad82dc0ff0531e909bf86006a251b4112b416

  Download at: https://github.com/getarcaneapp/arcane/releases/tag/v3.3.0

  Update available! New version: v3.3.0
```

`doctor` does not check whether the API key is valid. The example's `arc_exampleexampleexample1234` is not a real key, yet every item became `ok`. `version` prints the CLI's and the server's versions side by side. Because `-c` was not given, the default configuration is used.

## Choose an agent

By default, `arcane-cli` commands act on all agents. A command that fetches a list returns the results for each agent together. To narrow it down to one, add `--agent <ID>`. The manager's host is `--agent 0`.

```console
$ arcane-cli containers list --agent 0 --json | jq -r '(.data // .)[] | .names[0]' | head -3
arcane
gitea
hook
```

For commands that make changes, get into the habit of adding `--agent` to narrow the target to one. A `settings set` that was run without `--agent` reached both docker01 and docker02 (found in an experiment).

## Get output as JSON

With `--output json` (`--json`), machine-readable JSON comes back. The shape of a list, however, is not uniform across commands. Some return `{"data": [...]}`, and some return the array itself. In `jq`, write `(.data // .)` so that it works for both.

```console
$ arcane-cli projects list --agent 0 --json | jq -r '(.data // .)[] | [.name, .status] | @tsv'
shop	running
wiki	running
notes	running
```

The CLI's list returns up to 20 items at a time. You can change the number with `config set pagination.default.limit 100`, and you can also change it per resource with `pagination.resources.<name>.limit`.

## Other operations

| Command and options | Description |
|---|---|
| `completion <shell>` | Prints the completion script for bash, zsh, fish, or powershell |
| `generate secret` / `apikey` / `tls` / `mtls` | Creates an encryption key, an API key, an HTTPS certificate, or an agent's mTLS certificate. Sends nothing to the server |
| `self-update` | Updates `arcane-cli` itself. Not tested |
| `podman` | Handles Podman pods, Quadlets, Kubernetes YAML, and secrets. This book does not cover Podman, so this was not tested |
| `--yes` | Skips confirmation |
| `--request-timeout 2m` | Changes how long to wait for one call |
| `--no-color` | Turns off color |

The chapters where the commands for each operation mainly appear are as follows. `/app/arcane` inside the container also has an `admin`, and the password reset is done with that one. It is a different thing from `arcane-cli admin` ([When you forget the administrator password](../access/recovery.md)).

| Chapter | Commands |
|---|---|
| Part 3 | `projects`, `templates`, `variables` |
| Part 4 | `agents` |
| Part 5 | `containers`, `images`, `volumes`, `networks`, `registries`, `system` |
| Part 6 | `updater`, `gitops`, `repos`, `admin backups`, `volumes backups` |
| Part 7 | `activities`, `jobs`, `admin notifications`, `webhooks` |
| Part 8 | `admin users`, `admin roles`, `admin api-keys`, `admin oidc`, `auth` |
| Part 9 | `settings`, `system`, `images vulnerabilities` |

## Commands that did not work in 3.2.1

These are the commands that did not work as expected, within the range that was tested. What was confirmed is only that calling `admin users create`, `admin oidc create`, and `admin backups delete` through the API does the same thing.

| Command | What happened |
|---|---|
| `admin users create` | Refused with a 422, because it sends an empty `timeFormat` ([Users and permissions](../access/README.md)) |
| `admin oidc create` | Refused with a 422, because it sends an empty `source` ([Single sign-on with OIDC](../access/oidc.md)) |
| `admin backups delete` / `restore` | The target is fixed to `--agent 0`, so it cannot reach an agent's backups |
| `admin notifications settings get` | Fails to parse the output |
| `templates get <name>` | Terminated abnormally |

The API is covered in [Call the API directly](../api/README.md).

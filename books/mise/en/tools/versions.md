# Specifying versions

How precisely you write a version differs from project to project. Sometimes it is enough for the major version to match; other times you want to fix the patch level as well. In mise, a request means exactly as much as the precision you wrote.

## How to write a request

| Request | Example | What is selected |
|---|---|---|
| Exact version | `"24.22.3"` | That version |
| Prefix match | `"24"`, `"3.14"` | A version that starts with those numbers |
| `latest` | `"latest"` | The version the backend regards as the latest |
| Alias | `"lts"` | The request that the alias points to. For Node.js, `lts` points to the major version of the current LTS |
| `prefix:` | `"prefix:1.20"` | A prefix match. Even if a version with exactly that name exists, mise chooses from the versions that start with it |
| `ref:` | `"ref:main"` | A build from a branch or tag. Only backends that build from source support it |
| `path:` | `"path:/opt/node"` | Uses an existing directory as the install location |
| `system` | `"system"` | Does not use mise's copy; uses the command that is already on `PATH` |
| `sub-` | `"sub-2:lts"` | The version that another request points to, minus a number |

The same notation works for values in `mise.toml` and after the `@` on the command line.

A prefix match compares at the dots. `1.2` matches `1.2.3` but not `1.20`. Also, prefix matches and `latest` do not select pre-releases such as `1.0.0-rc1`.

## Finding out which version a request resolves to

`mise latest` prints the latest version that matches a request, without installing it.

```console
$ mise latest node@24
24.22.3
$ mise latest node
26.13.1
$ mise latest node@lts
26.13.1
```

You can see the list of published versions with `mise ls-remote`. The second argument narrows the list by prefix match.

```console
$ mise ls-remote node 24 | tail -3
mise WARN  1 newer node release hidden by minimum_release_age
24.22.1
24.22.2
24.22.3
```

The warning says that a recently published version was left out of the list. This mechanism is explained in [`mise outdated` / `mise upgrade`: bring tools up to date](upgrade.md).

## `--pin`: write the exact version

`mise use node@24` writes `24` in the config. If you want to write the version that was selected at that time, add `--pin`.

```console
$ mise use --pin node@24
mise by @jdx – installing 1 tool
mise ⇢ node@24.22.3  3ms · already installed
mise ████████████████ 1/1 · installed 0 tools · 1 already installed in 4ms
mise ~/src/sandbox/mise.toml tools: node@24.22.3
$ cat mise.toml
[tools]
node = "24.22.3"
```

When you write an exact version, every machine uses the same one. In exchange, you end up rewriting the config file every time there is a patch update. The way to leave the config at `24` and record the selected version in a separate file is the lockfile described in [`mise.lock`: lock the resolved versions](lock.md).

## Specifying more than one version for a tool

If you pass the same tool twice to `mise use`, the value becomes an array.

```console
$ mise use node@24 node@22
mise by @jdx – installing 2 tools
mise ⇢ node@24.22.3  2ms · already installed
mise node@22.23.5 v22.23.5
mise node@22.23.5 10.9.9
mise ✓ node@22.23.5  1.6s  node-v22.23.5-linux-x64.tar.gz
mise ████████████████ 2/2 · installed 1 tool · 1 already installed in 1.6s
mise ~/src/sandbox/mise.toml tools: node@24.22.3, node@22.23.5
$ cat mise.toml
[tools]
node = ["24", "22"]
$ mise exec -- node --version
v24.22.3
```

Both are installed, and on `PATH` the first version in the array comes first. Typing `node` runs 24. For a tool that has version-suffixed commands such as `python3.13`, as Python does, you can call the second and later versions by those names.

## `prefix:`: when a version with the same name exists

Prefix matching has an exception. If a version with exactly the same name as the request has been published, that one is selected. jq has both `1.7` and `1.7.1`.

```console
$ mise ls-remote jq 1.7
1.7
1.7.1
$ mise latest jq@1.7
1.7
```

**If you write `jq = "1.7"` and do a fresh install, you get 1.7, not 1.7.1.** If you want the latest of the 1.7 series, add `prefix:`.

```console
$ mise exec jq@prefix:1.7 -- jq --version
mise by @jdx – installing 1 tool
mise ✓ jq@1.7.1  2.0s  jq-linux-amd64
mise ████████████████ 1/1 · installed 1 tool in 2.0s
jq-1.7.1
```

`mise latest` also answered 1.7 for a request with `prefix:` (`mise latest jq@prefix:1.7`). For tools that name their versions this way, the reliable approach is to check the version actually in use with `mise ls --current`.

## Overriding with an environment variable

The environment variable `MISE_<TOOL>_VERSION` takes precedence over the requests in every config file. You can use it to try another version just once without changing the config.

```console
$ MISE_NODE_VERSION=26 mise exec -- node --version
v26.13.1
```

## Notation you cannot use

Range requests like npm's `^24` or `>=20` do not work. mise prints a warning and then treats the string as a version as it is, so the installation fails.

```console
$ mise use node@^24
mise WARN  semver range "^24" is not supported for node (source: command argument); use a concrete version or version prefix
mise by @jdx – installing 1 tool
mise ✗ node@^24  1.0s · failed: HTTP status client error (404 Not Found) for url (https://nodejs.org/dist/v%5E24/node-v%5E24.tar.gz)
mise ████████████████ 1/1 · installed 0 tools · 1 failed in 1.0s
mise ERROR Failed to install core:node@^24: HTTP status client error (404 Not Found) for url (https://nodejs.org/dist/v%5E24/node-v%5E24.tar.gz)
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

When the installation fails, `mise.toml` is not rewritten. To say "any 24.x version", writing `24` is enough.

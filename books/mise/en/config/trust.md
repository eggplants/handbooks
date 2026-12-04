# `mise trust`: trust a config file

It would be a problem if cloning an unfamiliar repository and running `cd` were enough to make something run. `mise.toml` is a config file, but what it can do is close to a script. `_.source` in `[env]` runs a shell script, `exec()` in a template runs a command, and `_.path` rewrites `PATH`. An activated shell reads the config each time you change directories, so if nothing stopped it, `cd` would be the trigger for execution.

That is why mise does not load a config file that can execute code until it is trusted.

## Untrusted config

Suppose a repository you cloned has the following `mise.toml`.

```console
$ cat mise.toml
[tools]
jq = "1.8"

[env]
API_BASE = "https://api.example.com"
```

If you run mise where there is no terminal, you get an error.

```console
$ mise env
mise ERROR error parsing config file: ~/src/cloned/mise.toml
mise ERROR Config files in ~/src/cloned/mise.toml are not trusted.
Trust them with `mise trust`. See https://mise.jdx.dev/cli/trust.html for more information.
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

In a terminal, the same situation prompts `mise config files in <directory> are not trusted. Trust them?`, and you choose from Yes, No, and All. If you choose No, the directory is recorded as one to ignore, and it is skipped without a prompt until you run `mise trust`.

An activated shell does not ask. It prints a warning and skips that config.

```console
$ cd ~/src/cloned
mise WARN ~/src/cloned/mise.toml is not trusted, run `mise trust` to enable it
$ echo "API_BASE=[$API_BASE]"
API_BASE=[]
```

## `mise trust`: read the contents first, then trust

Read the config file and the tasks and scripts it calls, and if you find nothing wrong, run `mise trust`.

```console
$ mise trust
mise trusted ~/src/cloned
$ echo "API_BASE=[$API_BASE]"
API_BASE=[https://api.example.com]
```

Trust is recorded not for a file but for the directory that has the config. `mise.local.toml` and the other files in the same directory are trusted along with it. You can check the state with `--show`.

```console
$ mise trust --show
~/src/cloned: trusted
```

To revoke it, use `mise untrust`.

```console
$ mise untrust
mise untrusted ~/src/cloned
```

## Config that needs no trust

Not every `mise.toml` needs trust. A file that contains no template syntax and has only the following is loaded without trust.

- `min_version`
- `[tools]` whose values are only version strings (or arrays of them)
- `[tasks]`

Remove `[env]` from the `mise.toml` above and add a task.

```console
$ cat mise.toml
[tools]
jq = "1.8"

[tasks.hi]
run = "echo hi"
$ mise ls --current
jq    1.8.2    ~/src/cloned/mise.toml      1.8
node  26.13.1  ~/.config/mise/config.toml  lts
$ mise tasks ls
hi
```

Even in the untrusted state, the tools and the task are loaded. A task is loaded without trust because loading alone executes nothing. A task runs only when you decide to run it.

If the file has anything else, even one item (`[env]`, `[settings]`, `[hooks]`, a tool request with options, and so on), it needs trust.

## Commands that run code trust implicitly

**`mise install`, `mise exec`, and `mise run` trust the config they load without asking.** Running them is itself the decision to run that project's code. In an unfamiliar repository, read `mise.toml` and the contents of its tasks before you run them.

A file that you wrote yourself with `mise use` or `mise set` is also trusted at the moment you write it. These two rules are why you never had to run `mise trust` in the [Basic usage](../basics/README.md) chapter.

In CI, all config is treated as trusted. mise decides that it is running in CI from environment variables such as `CI`.

## Trusting by location

To trust everything under your own working directory at once, write it in `trusted_config_paths` in the global config.

```toml
# write this in ~/.config/mise/config.toml
[settings]
trusted_config_paths = ["~/src/work"]
```

This setting works only in the global config. If you write it in a project's `mise.toml`, it is ignored. A repository cannot make itself trusted.

## Making it stricter

Paranoid mode (the `paranoid` setting) removes the exceptions for config that needs no trust and requires trust for every config file other than the global config. Conversely, in safe mode, which you turn on by setting `MISE_SAFE=1`, a project's `[env]` and `[settings]` are ignored and `_.source` is not run. You can use it when you look around an unfamiliar repository before deciding whether to trust it.

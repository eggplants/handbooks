# `mise install` / `mise ls` / `mise prune`: install, check, and clean up

`mise use` is the command for when you choose tools yourself. When you clone a repository that has a `mise.toml` someone else wrote, you want to get the tools it lists without changing the config. That is what `mise install` does.

## `mise install`: set up the tools listed in the config

As an example, take a project, `~/src/api`, that has the following `mise.toml`.

```console
$ cat mise.toml
[tools]
node = "22"
jq = "1.7"
shellcheck = "latest"
$ mise ls --current
jq          1.7 (missing)     ~/src/api/mise.toml  1.7
node        22.23.5           ~/src/api/mise.toml  22
shellcheck  0.11.0 (missing)  ~/src/api/mise.toml  latest
```

`(missing)` means that a request exists but the tool is not installed. Node.js 22 is already there, because you installed it for another project. `mise install` with no arguments installs only what is missing.

```console
$ mise install
mise by @jdx – installing 3 tools
mise ⇢ node@22            0ms · already installed
mise ✓ shellcheck@0.11.0  1.4s  shellcheck-v0.11.0.linux.x86_64.tar.xz
mise ✓ jq@1.7             1.6s  jq-linux-amd64
mise ████████████████ 3/3 · installed 2 tools · 1 already installed in 1.6s
```

Installations proceed in parallel, so the order of the lines changes from run to run.

`mise install` does not rewrite the config file. With arguments, it behaves as follows.

| Command | What is installed |
|---|---|
| `mise install` | Tools that the config lists and that are not yet installed |
| `mise install node` | The version of Node.js that the config selects |
| `mise install node@24` | The latest 24.x version. Even if an older 24.x is installed, it installs the newer one |
| `mise install node@24.21.0` | That version |

## `mise ls`: list what is installed

`mise ls` without `--current` shows all installed versions.

```console
$ mise ls
jq          1.7      ~/src/api/mise.toml  1.7
node        22.23.5  ~/src/api/mise.toml  22
node        24.22.3
node        26.13.1
ripgrep     16.0.0
shellcheck  0.11.0   ~/src/api/mise.toml  latest
```

Rows with the third and fourth columns filled in are the versions that are active in the current directory. Empty rows are installed but not used here. If you pass a tool name, you can narrow the list to that tool (`mise ls node`).

## `mise where` / `mise which` / `mise tool`: look up locations and details

```console
$ mise where jq
/home/alice/.local/share/mise/installs/jq/1.7
$ mise which jq
/home/alice/.local/share/mise/installs/jq/1.7/jq
```

`mise where` prints a tool's install location, and `mise which` prints the path of a command's actual file. What you pass to `mise which` is the name of a command, not of a tool (for ripgrep, `mise which rg`).

`mise tool` shows information about one tool in one place.

```console
$ mise tool jq
Backend:            aqua:jqlang/jq
Description:        Command-line JSON processor
Installed Versions: 1.7
Active Version:     1.7
Requested Version:  1.7
Config Source:      ~/src/api/mise.toml
Tool Options:       [none]
Security:           checksum (sha256), github_attestations
```

`Backend` shows the source, and `Security` shows how the downloaded file is verified.

## `mise unuse`: remove from the config

`mise unuse` is the opposite of `mise use`: it deletes a request from the config.

```console
$ mise unuse --yes shellcheck
mise removed: shellcheck from ~/src/api/mise.toml
mise scanning tracked configs resolving tools for this directory
mise scanning tracked configs listing installed versions
mise scanning tracked configs checking running processes
mise scanning tracked configs ✓ done
mise by @jdx – removing 1 tool
mise ✓ shellcheck@0.11.0  1ms
mise ████████████████ 1/1 · removed 1 tool in 1ms
$ cat mise.toml
[tools]
node = "22"
jq = "1.7"
```

After removing the request from the config, mise checks whether any other project uses that version, and if nothing does, it deletes the installation as well. mise remembers the locations of the config files it has loaded so far (`~/.local/state/mise/tracked-configs`) and checks those.

**If you run it where there is no terminal (in a script, for example) without `--yes`, the request is removed from the config but the installation is not deleted.** This is because there is no one to answer the confirmation prompt. You can delete what is left with `mise prune`, described next. To keep the installation, add `--no-prune`.

`mise uninstall` leaves the config alone and deletes only the installation (`mise uninstall node@24.21.0`). If the request remains in the config, the next `mise install` installs it again.

## `mise prune`: delete versions that are not used

As you move to newer versions or try something once with `mise exec`, versions that no config uses pile up. `mise ls --prunable` lists them. The following example shows the state after running `mise exec jq@1.6 -- jq --version` once.

```console
$ mise ls --prunable
jq  1.6
```

`mise prune --dry-run` also shows the reason for each deletion.

```console
$ mise prune --dry-run
mise pruned configuration links [dryrun]
mise scanning tracked configs resolving tools for this directory
mise scanning tracked configs listing installed versions
mise scanning tracked configs checking running processes
mise scanning tracked configs ✓ done
mise jq@1.6 is prunable: jq is required at 1.7 by ~/src/api/mise.toml
mise jq@1.6 [dryrun]  uninstall
mise jq@1.6 [dryrun]  remove ~/.local/share/mise/installs/jq/1.6, ~/.cache/mise/jq/1.6
mise jq@1.6 [dryrun]  ✓ done
```

Since only 1.7 of jq is required, mise judges that 1.6 can be deleted. If that looks right, delete it with `mise prune`.

```console
$ mise prune --yes
mise pruned configuration links
mise scanning tracked configs resolving tools for this directory
mise scanning tracked configs listing installed versions
mise scanning tracked configs checking running processes
mise scanning tracked configs ✓ done
mise by @jdx – removing 1 tool
mise ✓ jq@1.6  0ms
mise ████████████████ 1/1 · removed 1 tool in 0ms
```

The differences between the three commands are summarized below.

| Command | Does it rewrite the config? | Installations it deletes |
|---|---|---|
| `mise unuse node` | Removes the request | Versions that no config uses any more |
| `mise uninstall node@22` | Does not rewrite it | The version you specify |
| `mise prune` | Does not rewrite it | All versions that no config uses |

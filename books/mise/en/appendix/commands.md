# Command reference

This page groups the commands covered in this book by purpose. A name in parentheses is an alias. You can see each command's options with `mise <command> --help`.

## Tools

| Command | Description | Page that explains it |
|---|---|---|
| `mise use <tool>@<version>` (`u`) | Installs a tool and writes it to the config | [`mise use`: install a tool and write it to the config](../basics/use.md) |
| `mise unuse <tool>` (`rm`, `remove`) | Removes it from the config and deletes installations that are no longer used | [`mise install` / `mise ls` / `mise prune`: install, check, and clean up](../tools/install.md) |
| `mise install` (`i`) | Installs the tools listed in the config | Same as above |
| `mise uninstall <tool>@<version>` | Deletes an installation | Same as above |
| `mise prune` | Deletes versions that no config uses | Same as above |
| `mise ls` (`list`) | Lists the installed versions and the active versions | Same as above |
| `mise where <tool>` | Prints the install location | Same as above |
| `mise which <command>` | Prints the path of a command's real executable | Same as above |
| `mise tool <tool>` | Shows a tool's backend and versions | Same as above |
| `mise ls-remote <tool>` | Lists the versions that can be installed | [Specifying versions](../tools/versions.md) |
| `mise latest <tool>@<request>` | Prints the latest version that matches a request | Same as above |
| `mise exec -- <command>` (`x`) | Sets up tools and environment variables and runs the command | [`mise exec` / `mise shell`: use tools temporarily](../tools/exec.md) |
| `mise shell <tool>@<version>` (`sh`) | Switches versions in the current shell only | Same as above |
| `mise en` | Opens a new shell with tools and environment variables set up | Same as above |
| `mise registry` | Lists the registry's names and backends | [Backends: install from `npm:` or `github:`](../tools/backends.md) |
| `mise search <term>` | Searches for tools by name and description | Same as above |
| `mise backends ls` | Lists the backends | Same as above |
| `mise lock` | Creates or updates the lockfile | [`mise.lock`: lock the resolved versions](../tools/lock.md) |
| `mise outdated` | Lists the tools that have newer versions | [`mise outdated` / `mise upgrade`: bring tools up to date](../tools/upgrade.md) |
| `mise upgrade` (`up`) | Updates tools | Same as above |
| `mise self-update` | Updates mise itself | Same as above |

## Shell

| Command | Description | Page that explains it |
|---|---|---|
| `mise activate <shell>` | Prints the script that integrates mise with a shell | [`mise activate`: integrate with your shell](../basics/activate.md) |
| `mise deactivate` | Turns off the integration in the current shell | [Shell integration](../shell/README.md) |
| `mise reshim` | Rebuilds shims | [Shims: use tools from editors and scripts](../shell/shims.md) |
| `mise completion <shell>` | Prints the completion script | [Installing `mise`](../intro/install.md) |
| `mise doctor` (`dr`) | Inspects the config and reports problems | Same as above |
| `mise implode` | Deletes mise and its data | Same as above |

## Environment variables

| Command | Description | Page that explains it |
|---|---|---|
| `mise set <name>=<value>` | Writes an environment variable to the config. With no arguments, lists them | [`mise set`: write an environment variable to the config](../basics/set.md) |
| `mise unset <name>` | Removes an environment variable from the config | Same as above |
| `mise env` (`e`) | Prints the environment that mise prepares | [Environment variables](../env/README.md) |

## Tasks

| Command | Description | Page that explains it |
|---|---|---|
| `mise run <task>` (`r`) | Runs a task and its dependencies | [`mise run`: run a task](../basics/run.md) |
| `mise tasks ls` | Lists tasks | Same as above |
| `mise tasks info <task>` | Shows a task's definition | [`[tasks]`: write tasks in `mise.toml`](../tasks/toml.md) |
| `mise tasks deps <task>` | Shows a task's dependencies as a tree | Same as above |
| `mise tasks add <task> -- <command>` | Appends a task to the config | Same as above |
| `mise watch <task>` (`w`) | Runs the task again each time a file changes | [`sources` / `outputs`: run only when something changed](../tasks/sources.md) |

## Config

| Command | Description | Page that explains it |
|---|---|---|
| `mise config ls` | Lists the loaded config files | [How config files layer](../config/README.md) |
| `mise config get <key>` | Prints a value from a config file | |
| `mise trust` | Trusts a config file | [`mise trust`: trust a config file](../config/trust.md) |
| `mise untrust` | Revokes trust | Same as above |
| `mise settings ls` | Lists settings | [`mise settings`: change how `mise` itself behaves](../config/settings.md) |
| `mise settings set <name> <value>` | Writes a setting | Same as above |
| `mise settings add <name> <value>` | Adds a value to an array setting | Same as above |
| `mise settings unset <name>` | Removes a setting | Same as above |
| `mise cache clear` | Deletes the cache | [Config files and locations](files.md) |
| `mise generate github-action` | Prints a GitHub Actions workflow | [Using `mise` in GitHub Actions](../recipes/github-actions.md) |
| `mise generate config` | Creates `mise.toml` from `.tool-versions` and similar files | [Migrating from `asdf` or `nvm`](../recipes/migrate.md) |

## dotfiles

`mise dotfiles` can be shortened to `mise dot`.

| Command | Description | Page that explains it |
|---|---|---|
| `mise dot track <path>` | Tracks a file or directory | [`mise dot track`: keep a history in place](../dotfiles/track.md) |
| `mise dot untrack <path>` | Stops tracking | Same as above |
| `mise dot save` | Saves the current contents of tracked files | Same as above |
| `mise dot status` (`ls`) | Shows the state of dotfiles and history | Same as above |
| `mise dot history` | Lists checkpoints | Same as above |
| `mise dot history diff` | Shows the diff of a checkpoint | Same as above |
| `mise dot rollback <path>` | Restores an earlier version | Same as above |
| `mise dot undo` | Cancels the changes that the previous operation made to tracked files | Same as above |
| `mise dot watch` | Watches tracked files and saves each time they change | Same as above |
| `mise dot apply` | Applies the `[dotfiles]` declarations | [`mise dot apply`: deploy from a repository](../dotfiles/deploy.md) |
| `mise dot diff` | Shows what would change if you applied | Same as above |
| `mise dot add <path>` | Takes a target's contents into its source file | Same as above |
| `mise dot unapply` | Removes deployed files and edits | [`line` / `block`: rewrite only part of a file](../dotfiles/edits.md) |
| `mise dot origin set <URL>` | Sets where history is shared | [`mise dot origin` / `mise dot sync`: share between machines](../dotfiles/sync.md) |
| `mise dot sync` | Sends checkpoints and fetches changes from other machines | Same as above |
| `mise dot pull` | Writes fetched changes to files | Same as above |
| `mise dot conflicts <path>` | Compares the two conflicting versions | Same as above |

## bootstrap

`mise bootstrap` can be shortened to `mise bs`.

| Command | Description | Page that explains it |
|---|---|---|
| `mise bootstrap` | Applies all declarations | [`mise bootstrap`: declare and apply](../bootstrap/apply.md) |
| `mise bootstrap --dry-run` | Shows what would happen | Same as above |
| `mise bootstrap status` | Shows the state of each declaration | Same as above |
| `mise bootstrap plan` | Lists changes for declarations whose state can be compared | [`[bootstrap.packages]`: install OS packages](../bootstrap/packages.md) |
| `mise bootstrap packages status` | Shows the state of packages | Same as above |
| `mise bootstrap packages apply` | Installs packages | Same as above |
| `mise bootstrap packages use <package>` | Adds a package to the config and installs it | Same as above |
| `mise bootstrap packages upgrade` | Updates installed packages | Same as above |
| `mise bootstrap repos status` | Shows the state of repositories | [Repositories, hooks, and the `bootstrap` task](../bootstrap/repos.md) |
| `mise bootstrap services apply` | Installs services | [`mise dot track`: keep a history in place](../dotfiles/track.md) |
| `mise bootstrap --from <URL>` | Fetches a repository and applies its config | [`--from` / `--adopt`: build a machine from a repository](../bootstrap/from.md) |
| `mise bootstrap --adopt <URL>` | Takes a repository in as this machine's config | Same as above |

## Commands this book does not cover

The version this book covers has the following other commands.

| Command | Description |
|---|---|
| `mise plugins` | Manages asdf and vfox plugins |
| `mise tool-alias`, `mise shell-alias` | Manage aliases for tool names and shell aliases |
| `mise sync` | Makes versions installed by other tools, such as nvm and pyenv, usable from mise |
| `mise link` | Registers a tool you built yourself as a mise version |
| `mise edit`, `mise fmt` | Edit `mise.toml` interactively, and format it |
| `mise vars` | Manages values for templates (`[vars]`) |
| `mise token` | Shows the tokens used for Git hosts |
| `mise ssh`, `mise bootstrap remote` | Set up other machines over SSH |
| `mise mcp`, `mise lsp` | Start an MCP server and an LSP server |
| `mise daemons`, `mise deps`, `mise oci`, `mise secrets` | Experimental features |

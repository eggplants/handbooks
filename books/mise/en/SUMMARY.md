# Summary

- [Introduction](README.md)

## Part 1: Getting started

- [Overview](intro/README.md)
  - [What `mise` is](intro/what.md)
  - [Requirements](intro/requirements.md)
  - [Installing `mise`](intro/install.md)
- [Basic usage](basics/README.md)
  - [`mise use`: install a tool and write it to the config](basics/use.md)
  - [`mise set`: write an environment variable to the config](basics/set.md)
  - [`mise run`: run a task](basics/run.md)
  - [`mise activate`: integrate with your shell](basics/activate.md)

## Part 2: Using mise

- [How tool versions are decided](tools/README.md)
  - [Specifying versions](tools/versions.md)
  - [`mise install` / `mise ls` / `mise prune`: install, check, and clean up](tools/install.md)
  - [`mise exec` / `mise shell`: use tools temporarily](tools/exec.md)
  - [Backends: install from `npm:` or `github:`](tools/backends.md)
  - [`mise.lock`: lock the resolved versions](tools/lock.md)
  - [`mise outdated` / `mise upgrade`: bring tools up to date](tools/upgrade.md)
  - [Reading `.tool-versions` and `.nvmrc`](tools/version-files.md)
- [Shell integration](shell/README.md)
  - [Shims: use tools from editors and scripts](shell/shims.md)
- [Environment variables](env/README.md)
  - [`_.file` / `_.path` / `_.source`: read from files and scripts](env/directives.md)
  - [Writing values: templates, required variables, secret values](env/values.md)
- [Tasks](tasks/README.md)
  - [`[tasks]`: write tasks in `mise.toml`](tasks/toml.md)
  - [File tasks: turn a script into a task](tasks/file.md)
  - [`usage`: accept arguments and flags](tasks/arguments.md)
  - [`sources` / `outputs`: run only when something changed](tasks/sources.md)
- [How config files layer](config/README.md)
  - [`mise.local.toml` and `MISE_ENV`: split config by person and environment](config/environments.md)
  - [`mise trust`: trust a config file](config/trust.md)
  - [`mise settings`: change how `mise` itself behaves](config/settings.md)
- [dotfiles](dotfiles/README.md)
  - [`mise dot track`: keep a history in place](dotfiles/track.md)
  - [`mise dot apply`: deploy from a repository](dotfiles/deploy.md)
  - [`line` / `block`: rewrite only part of a file](dotfiles/edits.md)
  - [`mise dot origin` / `mise dot sync`: share between machines](dotfiles/sync.md)
- [bootstrap](bootstrap/README.md)
  - [`mise bootstrap`: declare and apply](bootstrap/apply.md)
  - [`[bootstrap.packages]`: install OS packages](bootstrap/packages.md)
  - [Repositories, hooks, and the `bootstrap` task](bootstrap/repos.md)
  - [`--from` / `--adopt`: build a machine from a repository](bootstrap/from.md)

## Part 3: Recipes

- [Setting up a new machine from scratch](recipes/new-machine.md)
- [Using `mise` in GitHub Actions](recipes/github-actions.md)
- [Using `mise` in Docker images](recipes/docker.md)
- [Migrating from `asdf` or `nvm`](recipes/migrate.md)

## Appendix

- [Config files and locations](appendix/files.md)
- [Environment variable reference](appendix/env.md)
- [Command reference](appendix/commands.md)

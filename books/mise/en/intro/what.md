# What `mise` is

mise is a command-line tool that combines installing development tools, setting environment variables, and running tasks. The name is pronounced "meez". It is short for mise en place, the French term for laying out all your ingredients and equipment before you start cooking.

It is developed by Jeff Dickey ([@jdx](https://github.com/jdx)), and the source is at <https://github.com/jdx/mise>. mise is written in Rust and licensed under the MIT license. The official documentation is published at <https://mise.jdx.dev>.

## Three things in one config file

The center of mise is the `mise.toml` file in the project root. The following config uses Node.js 24, sets `NODE_ENV`, and defines a task named `test`.

```toml
[tools]
node = "24"

[env]
NODE_ENV = "development"

[tasks.test]
description = "Run the tests"
run = "node --test"
```

When you run `mise run test` in a directory that has this file, mise installs Node.js 24 if it is missing, sets `NODE_ENV`, and then runs `node --test`.

```console
$ mise run test
[test] $ node --test
✔ greet (0.627908ms)
ℹ tests 1
ℹ suites 0
ℹ pass 1
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 61.43372
```

Each of the three sections corresponds to a job that a separate tool used to do.

| Section | What it does | Tools traditionally used |
|---|---|---|
| `[tools]` | Installs tools and switches versions per directory | `asdf`, `nvm`, `pyenv`, `rbenv` |
| `[env]` | Sets environment variables per directory | `direnv`, `dotenv` |
| `[tasks]` | Gives the project's commands names and runs them | `make`, `just`, npm scripts |

Because they live together, the sections can build on one another. A task runs with the tools from `[tools]` and the variables from `[env]` already in place, so you no longer need to write a precondition in the README such as "run `nvm use` first, then `make test`".

## Where tools come from

For language runtimes such as `node` and `python`, mise itself knows how to install them. For other tools, it looks up a mapping table called the registry to decide where to fetch them from. The registry in the version this book covers lists more than 1,000 names, and you can install a tool such as `ripgrep` or `jq` just by writing its name.

```console
$ mise use ripgrep
mise by @jdx – installing 1 tool
mise ✓ ripgrep@16.0.0  600ms  ripgrep-16.0.0-x86_64-unknown-linux-gnu.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 601ms
mise ~/src/hello/mise.toml tools: ripgrep@16.0.0
```

Tools that are not in the registry can be installed too, if you prefix the name with a source, as in `npm:prettier` or `github:casey/just`. The mechanism behind each source is called a backend. The details are in [Backends: install from `npm:` or `github:`](../tools/backends.md).

## Using the same idea for the whole machine

You can also put a file in the same format as a project's `mise.toml` at `~/.config/mise/config.toml`. This is called the global config, and mise reads it in every directory.

In the global config you can write machine setup as well as the same `[tools]`, `[env]`, and `[tasks]` that a project has. `[dotfiles]` keeps the history of config files such as `~/.bashrc` and deploys them from a repository. `[bootstrap]` declares OS packages, Git repositories to clone, and shell setup. When you run `mise bootstrap`, the machine is brought into the declared state.

```console
$ mise bootstrap status
packages  apt:tmux        3.4-1ubuntu0.2              installed
packages  apt:jq          1.7.1-3ubuntu0.24.04.3      installed
packages  apt:tree        2.1.1-2ubuntu3.24.04.2      installed
repos     ~/src/dotfiles  main                        current
repos     ~/src/hello     main                        current
dotfiles  ~/.bashrc       track                       tracked
dotfiles  ~/.config/mise  track                       tracked
shell     bash_profile    bash ~/.bash_profile shims  applied
shell     bashrc          bash ~/.bashrc activate     applied
tools     node@24         24.22.3                     installed
```

These two are covered in the [dotfiles](../dotfiles/README.md) and [bootstrap](../bootstrap/README.md) chapters of Part 2. If you only use mise in projects, you can skip them.

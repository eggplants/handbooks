# `mise bootstrap`: declare and apply

Start with a small declaration: shell integration, one tool, and one task at the end to check. In the [Basic usage](../basics/README.md) chapter, you wrote the `mise activate` line in `~/.bashrc` yourself. Now you have mise write it.

## Writing the declaration

Add three sections to `laptop`'s global config.

```console
$ cat ~/.config/mise/config.toml
[dotfiles]
"~/.bashrc" = { mode = "track" }
"~/.config/mise" = { mode = "track" }

[tools]
node = "24"

[bootstrap.mise_shell_activate]
bash = true

[tasks.bootstrap]
run = "node --version"
```

`bash = true` in `[bootstrap.mise_shell_activate]` declares that mise should write the lines that integrate mise into bash's two config files. For zsh, write `zsh = true`, and for fish, `fish = "auto"`.

## `mise bootstrap status`: compare with the current state

```console
$ mise bootstrap status
dotfiles  ~/.bashrc       track                       tracked
dotfiles  ~/.config/mise  track                       tracked
shell     bash_profile    bash ~/.bash_profile shims  missing
shell     bashrc          bash ~/.bashrc activate     missing
tools     node@24         24.22.3                     missing
```

For each declaration, `status` shows whether the machine is in that state. The two shell settings and Node.js are `missing`.

## `--dry-run`: see what would happen

```console
$ mise bootstrap --dry-run
mise bootstrap: dotfiles
mise files: all files are applied
mise bootstrap: shell activation
edit ~/.bash_profile (block:activate)
edit ~/.bashrc (block:activate)
mise bootstrap: tools
mise node@24.22.3  ⇢ would install
mise bootstrap: running `bootstrap` task
[bootstrap] $ node --version
```

Lines that start with `mise bootstrap:` mark the divisions between parts. There is nothing to change in dotfiles, the shell setup edits two files, and the tools part installs Node.js. For the `bootstrap` task at the end, the command is displayed instead of being run.

## Applying

```console
$ mise bootstrap
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise bootstrap: dotfiles
mise files: all files are applied
mise bootstrap: shell activation
mise edits: applied ~/.bash_profile (block:activate), ~/.bashrc (block:activate)
mise bootstrap: tools
mise by @jdx – installing 1 tool
mise node@24.22.3 v24.22.3
mise node@24.22.3 11.19.1
mise ✓ node@24.22.3  3.6s  node-v24.22.3-linux-x64.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 3.6s
mise bootstrap: running `bootstrap` task
[bootstrap] $ node --version
v24.22.3
mise WARN  history: omitted: ~/.config/mise/config.local.toml (machine-local configuration)
```

(Two lines of installation progress are omitted. The first and last lines are the notice, explained in [`mise dot origin` / `mise dot sync`: share between machines](../dotfiles/sync.md), that `config.local.toml` is excluded from sharing.)

`status` shows that everything is now satisfied.

```console
$ mise bootstrap status
dotfiles  ~/.bashrc       track                       tracked
dotfiles  ~/.config/mise  track                       tracked
shell     bash_profile    bash ~/.bash_profile shims  applied
shell     bashrc          bash ~/.bashrc activate     applied
tools     node@24         24.22.3                     installed
```

## What was written to the shell config

```console
$ cat ~/.bashrc
export EDITOR=vim
alias ll='ls -l'
alias gs='git status'
alias gd='git diff'
# >>> mise:activate >>> managed by mise — do not edit between markers
eval "$(mise activate bash)"
# <<< mise:activate <<<
$ cat ~/.bash_profile
# >>> mise:activate >>> managed by mise — do not edit between markers
eval "$(mise activate bash --shims)"
# <<< mise:activate <<<
```

A block enclosed in markers, the same kind you saw in [`line` / `block`: rewrite only part of a file](../dotfiles/edits.md), was added. The original contents remain.

The two files have different lines. Activation was written to `~/.bashrc`, which interactive shells read, and shims were written to `~/.bash_profile`, which login shells read. Programs such as editors inherit their environment from the login shell's config, so shims go there. In other words, mise wrote the combination explained in [Shims: use tools from editors and scripts](../shell/shims.md).

When you open a new shell, the integration is working.

```console
$ node --version
v24.22.3
$ mise doctor | head -3
version: 2026.11.14 linux-x64 (2026-11-24)
activated: yes
shims_on_path: yes
```

**The lines that were written call `mise` by name.** If `mise` is not on `PATH` when the shell's config file is read, the integration fails. If you installed it in `~/.local/bin` with the install script, you need to add `~/.local/bin` to `PATH` before that line. If there is already a setting that adds `~/.local/bin` to `PATH`, as in Ubuntu's default `~/.profile`, that is enough.

Also, a bash login shell reads `~/.bash_profile` but not `~/.bashrc`. Unless `~/.bash_profile` is set up to load `~/.bashrc`, only shims are active in an interactive login shell.

## You can run it as many times as you like

If you run it again, nothing changes, because there is nothing to change.

```console
$ mise bootstrap
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise bootstrap: dotfiles
mise files: all files are applied
mise bootstrap: shell activation
mise edits: all edits are applied
mise bootstrap: tools
mise by @jdx – installing 1 tool
mise ⇢ node@24  2ms · already installed
mise ████████████████ 1/1 · installed 0 tools · 1 already installed in 2ms
mise all tools are installed
mise bootstrap: running `bootstrap` task
[bootstrap] $ node --version
v24.22.3
mise WARN  history: omitted: ~/.config/mise/config.local.toml (machine-local configuration)
```

The `bootstrap` task, however, runs every time. The parts with declarations can be compared with the state, but tasks and hooks are commands, so there is nothing to compare.

If `mise bootstrap` fails partway, it does not roll back the changes made so far. Fix the cause of the failure and run it again. The parts that are already done are skipped.

## Changes to tracked files can be undone

`~/.bashrc` is tracked, so `mise bootstrap` records a checkpoint before and after it rewrites the file. If you do not like the block that was written, you can undo the changes `mise bootstrap` made to tracked files with `mise dot undo`.

## `--only` / `--skip`: choose which parts to run

When you change only part of the config, you can apply just that part.

```console
$ mise bootstrap --only tools --dry-run
mise bootstrap: tools
mise all tools are installed
```

`--only` runs only the parts you name. Conversely, `--skip` runs everything except the parts you name (`mise bootstrap --skip task`). You can write several names separated by commas. You cannot use the two at the same time. The part names are `packages`, `repos`, `dotfiles`, `mise-shell-activate`, `tools`, `task`, and so on, and if you pass a wrong name, the list of valid names is shown.

## Checking the state in CI

`mise bootstrap status --missing` exits with code 1 if anything differs from the declarations. The output is the same as `status`.

```console
$ mise bootstrap status --missing; echo "exit=$?"
dotfiles  ~/.bashrc       track                       tracked
dotfiles  ~/.config/mise  track                       tracked
shell     bash_profile    bash ~/.bash_profile shims  applied
shell     bashrc          bash ~/.bashrc activate     applied
tools     node@24         24.22.3                     installed
exit=0
```

# Repositories, hooks, and the `bootstrap` task

Even with the packages and tools in place, the machine is still empty. There are no repositories to work in, and no dotfiles. Cloning repositories can be written as a declaration. For follow-up steps, such as deploying dotfiles after cloning, use hooks and tasks.

## `[bootstrap.repos]`: repositories to keep cloned

Declare two repositories in the global config.

```toml
[bootstrap.repos]
"~/src/dotfiles" = { url = "/srv/git/dotfiles.git" }
"~/src/hello" = { url = "/srv/git/hello.git" }
```

The key is where to clone to, and `url` is where to fetch from. You can also specify a branch or tag with `ref`. As before, the URLs in the example are bare repositories on the same machine.

`laptop` already has `~/src/dotfiles`.

```console
$ mise bootstrap repos status
~/src/dotfiles  /srv/git/dotfiles.git     current
~/src/hello     /srv/git/hello.git        missing
```

mise clones only the repositories whose destination does not exist yet. It does not touch a checkout that is already there. To pull in new commits, run `mise bootstrap --update`. If the checkout has uncommitted changes, mise reports a failure and does not overwrite them.

## `[bootstrap.hooks]`: run commands at set points

There is something you want to do after cloning a repository. The `mise.toml` in `~/src/dotfiles` has the deployment declarations that you wrote in [`mise dot apply`: deploy from a repository](../dotfiles/deploy.md). On a new machine, you want to apply them right after cloning.

```toml
[bootstrap.hooks]
post-repos = "mise trust ~/src/dotfiles && mise -C ~/src/dotfiles dot apply --yes"
```

`post-repos` is a hook that runs right after the repositories part finishes. It trusts the repository that was just cloned and applies the `[dotfiles]` in it.

The points where you can place hooks are as follows.

| Hook | When it runs |
|---|---|
| `pre-packages`, `post-packages` | Before and after packages |
| `pre-repos`, `post-repos` | Before and after repositories |
| `pre-dotfiles`, `post-dotfiles` | Before and after dotfiles |
| `pre-tools`, `post-tools` | Before and after tools |
| `final` | At the very end |

There are also hooks before and after macOS settings (`pre-defaults`, `post-defaults`) and before and after the login shell change (`pre-user`, `post-user`). For the value, you can write an array of commands as well as a command string.

## Applying

Check only the repositories part with `--dry-run`.

```console
$ mise bootstrap --only repos --dry-run
mise bootstrap: repos
mise repos: 1 repo(s) already current
git clone /srv/git/hello.git /home/alice/src/hello
mise bootstrap: post-repos hooks
sh -o errexit -c 'mise trust ~/src/dotfiles && mise -C ~/src/dotfiles dot apply --yes'
```

For hooks, the command is displayed instead of being run. You can see that when you choose a part with `--only repos`, that part's hooks run along with it.

```console
$ mise bootstrap --only repos
mise bootstrap: repos
mise repos: 1 repo(s) already current
Cloning into '/home/alice/src/hello'...
done.
mise repos: applied ~/src/hello
mise bootstrap: post-repos hooks
mise $ mise trust ~/src/dotfiles && mise -C ~/src/dotfiles dot apply --yes
mise trusted ~/src/dotfiles
mise files: all files are applied
mise edits: all edits are applied
$ ls ~/src
dotfiles
hello
```

(The two lines of notice about `config.local.toml` are omitted.)

`~/src/hello` was cloned and the hook ran. On `laptop`, the dotfiles are already applied, so the hook changed nothing.

**Hooks run every time you run `mise bootstrap`.** Unlike declarations, they cannot be compared with the state and skipped. Write commands in hooks that give the same result no matter how many times they run. The hook above meets this condition, because `mise dot apply` writes only what differs.

Hooks run in mise's own environment. The tools in `[tools]` are not on `PATH`, so a command that uses a tool goes through `mise exec`, as in `mise exec -- node --version`.

## The `bootstrap` task: the remaining steps

If there is a task named `[tasks.bootstrap]`, `mise bootstrap` runs it after all the other parts. It is an ordinary task, so it can use the tools in `[tools]`.

```toml
[tasks.bootstrap]
run = "node --version"
```

The example in this book is a single line for checking, but in practice you put steps here that you cannot write as declarations: creating the `~/.ssh` directory with the right permissions, checking the state of authentication, loading initial data into a development database, and so on.

It helps to think of the choice among declarations, hooks, and the task as follows.

| Means | Suited to |
|---|---|
| Declarations (`[bootstrap.packages]` and others) | Things whose state mise can check and bring into line. Use these first |
| Hooks | Commands that must run immediately before or after a specific part |
| The `bootstrap` task | The remaining steps, in no particular order. Steps that use tools |

Like hooks, the task runs every time. For a step that you want to do only once, check inside the task whether it is already done.

## The overall state

The global config with all the declarations so far now looks like this.

```toml
[dotfiles]
"~/.bashrc" = { mode = "track" }
"~/.config/mise" = { mode = "track" }

[tools]
node = "24"

[bootstrap.mise_shell_activate]
bash = true

[tasks.bootstrap]
run = "node --version"

[bootstrap.packages]
"apt:tmux" = "latest"
"apt:jq" = "latest"
"apt:tree" = "latest"

[bootstrap.repos]
"~/src/dotfiles" = { url = "/srv/git/dotfiles.git" }
"~/src/hello" = { url = "/srv/git/hello.git" }

[bootstrap.hooks]
post-repos = "mise trust ~/src/dotfiles && mise -C ~/src/dotfiles dot apply --yes"
```

`mise bootstrap status` shows that all of them are satisfied.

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

This configuration tracks `~/.config/mise`, and this file itself is inside it, so it goes into the history. Save it and send it to the origin.

```console
$ mise dot save
mise WARN  history: omitted: ~/.config/mise/config.local.toml (machine-local configuration)
mise history: nothing changed since the latest checkpoint
$ mise dot sync
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise history: published f809363
```

`mise dot save` had nothing to save, because each time you ran `mise bootstrap`, the change to the config file had been recorded in a checkpoint. `mise dot sync` sent them all together.

Now the shape of this machine is in the setup repository. On the next page, you use it to build another machine.

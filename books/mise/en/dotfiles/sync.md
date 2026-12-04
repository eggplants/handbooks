# `mise dot origin` / `mise dot sync`: share between machines

The tracking history exists only on that machine. If the disk breaks, it is lost, and it does not reach a second machine. If you send the history to a Git repository, it becomes a backup, and other machines can use the same config. mise calls this shared repository the origin, and it calls the repository that holds the tracked files the setup repository.

![laptop and desktop exchange the history of tracked files through the setup repository](../images/dotfiles-sync.svg)

## Before connecting

Prepare an empty private repository for the origin. In the example, instead of a GitHub repository, a bare repository at `/srv/git/setup.git` is used. In practice, the URL would look like `git@github.com:alice/setup.git`.

**When you connect, every checkpoint saved so far is sent.** A secret value that you have deleted from the current file is sent too if it remains in a past checkpoint. Before connecting, review what you have been tracking.

## Tracking the `mise` config too

You want the second machine to receive not only `~/.bashrc` but also the declaration of what you track. The declarations are written in the global config, so track the config directory too.

```console
$ mise dot track ~/.config/mise
mise history: saved baseline checkpoint 24
mise dotfiles: tracking ~/.config/mise (1 file, 44 B; declared in ~/.config/mise/config.toml)
```

(The third line, the message about how to save, is omitted.)

The checkpoint number has advanced to 24 because each time `mise dot apply` ran on the previous two pages, it recorded a checkpoint for the tracked files before and after.

If you track the whole directory, files you add later, such as those in `conf.d/`, are shared too. A file whose name ends in `.local.toml` is not shared even if it is inside a tracked directory. Put config that differs from machine to machine in `config.local.toml`.

## Connecting to the origin

```console
$ mise dot origin set /srv/git/setup.git --sync sync
Every committed tracked-file version is eligible for origin synchronization.
Setup repository: /srv/git/setup.git (branch main)
Sync mode sync: the watcher publishes saved commits and fetches periodically. Any conflict pauses publication and incoming application for the entire setup; local commits and fetching continue. Incoming changes are preflighted together and applied with a protective checkpoint and recovery journal. Applying never runs `mise bootstrap` or renders templates. Run `mise bootstrap` when the new declarations need to be applied.
The repository is empty: the first publication creates `main` with the mise marker.
Tracked files in the current commit:
  configuration: 1 file(s)
  tracked (home): 1 file(s)
All committed versions of explicitly tracked files are eligible for synchronization. Untracking does not erase earlier versions.
mise history: connected /srv/git/setup.git (sync); [history.origin] written to ~/.config/mise/config.local.toml
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise history: published 590636e
```

mise explained what would be sent, then connected and did the first sync. The last line shows that the history was sent.

The location of the origin is written in `config.local.toml`.

```console
$ cat ~/.config/mise/config.local.toml
[history.origin]
url = "/srv/git/setup.git"
branch = "main"
```

This file ends in `.local.toml`, so it is not shared. `1 files omitted from capture` in the output says that this file was left out of the capture. From now on, the same notice appears each time you run a command that touches tracked files.

Looking inside the repository, you can see that the files are split between two directories.

```console
$ git -C /srv/git/setup.git ls-tree -r --name-only main
.mise-history/format.toml
.mise-history/manifest.json
config/config.toml
home/.bashrc
```

`home/` holds the files from the home directory, and `config/` holds the files from mise's config directory. `.mise-history/` is a marker that shows this repository is a setup repository.

## Sync modes

`--sync` has three modes.

| Mode | Behavior |
|---|---|
| `sync` | The watcher sends saved checkpoints automatically and pulls in changes from other machines automatically |
| `manual` | Saving is done locally only. Exchange happens only when you run `mise dot sync` and `mise dot pull` |
| `fetch-only` | Fetches changes from other machines but does not send anything from this one. Changes are pulled in when you run `mise dot pull` |

The automatic exchange in `sync` mode is done by the watcher. If the watcher is not running, you need to run `mise dot sync` yourself even in `sync` mode. The examples in this chapter are in that state.

If you run it in a terminal without `--sync`, you are asked whether to enable automatic sharing. This is because `sync` means that changes from the origin rewrite your local files.

## Pulling in on the second machine

Move to the second machine, `desktop`. mise is installed, and `~/.bashrc` still has its initial two lines. Pass the setup repository to `mise bootstrap` with `--adopt`.

```console
$ mise bootstrap --adopt /srv/git/setup.git
```

This command fetches the repository and tries to put the tracked files back in their places. Here, however, it stops. The output ends with the following error.

```console
mise ERROR the setup from /srv/git/setup.git is paused; nothing was bootstrapped. `mise dot status` lists the paths that need attention. Existing files that differ are kept until you decide: `mise dot pull --take-remote-all` chooses the repository's version for every conflict, or `mise dot pull --take-remote <path>` and `mise dot pull --keep-local <path>` decide one at a time. A path held for another reason, such as a directory where the repository has a file, says so in `mise dot status` and needs that fix instead. Then run `mise bootstrap`
```

`desktop` already has a `~/.bashrc` whose contents differ from the repository's. mise does not silently overwrite an existing file. It waits without writing anything until you decide which to keep. The files that you need to decide on are listed in the `Conflicts` section of `mise dot status`.

```console
Conflicts (1) ✗
  ✗ ~/.bashrc
    unsaved edits: save or discard them first
    inspect with `mise dot conflicts ~/.bashrc`; resolve with `mise dot pull --take-remote ~/.bashrc` or `mise dot pull --keep-local ~/.bashrc`
  Sharing is paused for the entire setup; local history continues.
```

There is nothing in `desktop`'s `~/.bashrc` that you want to keep, so take the repository's version for everything.

```console
$ mise dot pull --take-remote-all
~/.config/mise/config.toml  create  configuration
~/.bashrc                   write   home/.bashrc
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise WARN  history: omitted: ~/.config/mise/config.local.toml (machine-local configuration)
mise history: configuration changed; declarations may differ from the applied setup: run `mise bootstrap --dry-run`
mise history: applied 2 incoming change(s)
$ cat ~/.bashrc
export EDITOR=vim
alias ll='ls -l'
alias gs='git status'
$ cat ~/.config/mise/config.toml
[dotfiles]
"~/.bashrc" = { mode = "track" }
"~/.config/mise" = { mode = "track" }
```

The `~/.bashrc` from `laptop` and the tracking declarations have arrived. mise saved the contents before replacing them, so you can cancel with `mise dot undo`. The origin's location is also written in `desktop`'s `config.local.toml`.

```console
$ mise dot origin
/srv/git/setup.git (branch main) declared in ~/.config/mise/config.local.toml; mode sync
```

If you want to decide from the start, you can write it all at once as `mise bootstrap --adopt /srv/git/setup.git --take-remote-all`. On a machine with no existing files, the files are written without any prompts.

## Sending and receiving changes

Add an alias on `desktop`, save it, and send it.

```console
$ echo "alias gd='git diff'" >> ~/.bashrc
$ mise dot save
mise WARN  history: omitted: ~/.config/mise/config.local.toml (machine-local configuration)
mise history: saved checkpoint 21: edited ~/.bashrc
$ mise dot sync
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise history: published 7bb6b72
```

Go back to `laptop` and run `mise dot sync`.

```console
$ mise dot sync
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise history: nothing new to publish
mise history: 1 incoming change(s) pending; `mise dot pull` applies them
```

`mise dot sync` sends what needs to be sent and fetches changes from other machines. The fetched changes have not yet been written to the files. `mise dot pull` writes them.

```console
$ mise dot pull
~/.bashrc  write  home/.bashrc
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise WARN  history: omitted: ~/.config/mise/config.local.toml (machine-local configuration)
mise history: applied 1 incoming change(s)
$ tail -2 ~/.bashrc
alias gs='git status'
alias gd='git diff'
```

The alias you added on `desktop` has reached `laptop`. If you are running the watcher and the mode is `sync`, the watcher does this `save`, `sync`, and `pull` for you.

## When both machines change the same file

If two machines change the same part of the same file separately, a conflict occurs. mise does not pick one and overwrite the other. It keeps both versions and pauses sharing. Local saving continues while sharing is paused.

Conflicts are shown in `mise dot status`. With `mise dot conflicts <file>`, you can see the difference between your local version and the repository's version. You decide which one to take with the options of `mise dot pull`.

| Command | Result |
|---|---|
| `mise dot pull --take-remote <file>` | Takes the repository's version |
| `mise dot pull --keep-local <file>` | Keeps your locally saved version and sends it |
| `mise dot pull --take-remote-all` | Takes the repository's version for every conflict |

To combine both contents, edit the file yourself while looking at the diff, save it with `mise dot save`, and then choose `--keep-local`.

## What is shared and what is not

Only the history of tracked files is shared. `mise dot pull` writes files and does nothing else.

- The source files for deployment (`copy`, `symlink`, `template`) are not shared unless you track them. The `~/src/dotfiles` from the previous pages is a separate repository that you pushed yourself.
- If you add `[tools]` to the global config and share it, the tools are not installed on other machines. What arrives is the config file, and installation happens when you run `mise install` or `mise bootstrap`.

Bringing the machine into line with that content after the config file arrives is the job of the next chapter, [bootstrap](../bootstrap/README.md).

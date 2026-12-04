# `mise dot track`: keep a history in place

When you try to manage a config file with Git, the first job is to move the file into a repository and link it back. Tracking skips that job. The file stays where it is, and mise records how its contents change.

## Tracking a file

```console
$ mise dot track ~/.bashrc
mise history: saved baseline checkpoint 1
mise dotfiles: tracking ~/.bashrc (1 file, 35 B; declared in ~/.config/mise/config.toml)
mise history: edits are saved when you run `mise dot save` (or `mise dot watch --once`; a file tracked with `--no-autosave` needs `mise dot save <path>`); to save them automatically, add a `[bootstrap.services.mise-history]` table with `builtin = "history-watch"` to your global config and run `mise bootstrap`
```

`mise dot track` did two things. One is that it saved the current contents as the first checkpoint (checkpoint 1). The other is that it wrote a declaration in the global config that this file is tracked.

```console
$ cat ~/.config/mise/config.toml
[dotfiles]
"~/.bashrc" = { mode = "track" }
```

A checkpoint is the contents of the tracked files at a point in time. Checkpoints are stored in a Git repository at `~/.local/state/mise/history/repo.git`, and `~/.bashrc` itself has not changed at all.

The long message on the third line tells you that there are two ways to save edits: run `mise dot save` yourself, or install a service that watches the files and saves automatically. Try the former first.

## Editing and saving

Add an alias.

```console
$ echo "alias gs='git status'" >> ~/.bashrc
```

`mise dot status` shows the tracking state in one place.

```console
$ mise dot status
✓ 1 entry up to date (`--verbose` lists them)

Tracking
  ✓ 1 entry · 1 file
  ✓ 1 checkpoint · latest 1 (baseline, 2026-12-03 21:29): tracked ~/.bashrc
  ⚠ unsaved changes: 1 path(s) since the latest checkpoint (~/.bashrc); `mise dot history diff` shows them

Repository
  none (`mise dot origin set <url>` synchronizes committed history).
  Local history: ~/.local/state/mise/history/repo.git

Automatic capture
  manual: edits are saved when you run `mise dot save` (or `mise dot watch --once`; a file tracked with `--no-autosave` needs `mise dot save <path>`); to save them automatically, add a `[bootstrap.services.mise-history]` table with `builtin = "history-watch"` to your global config and run `mise bootstrap`.

Next steps
  → mise dot save
```

The third line under `Tracking` tells you that `~/.bashrc` changed after the last checkpoint. `Next steps` at the end shows the command to run next. Save as it says.

```console
$ mise dot save
mise history: saved checkpoint 2: edited ~/.bashrc
$ mise dot history
2  2026-12-03 21:29  save      edited ~/.bashrc   1
1  2026-12-03 21:29  baseline  tracked ~/.bashrc  1
```

From the left, the columns of `mise dot history` are the checkpoint number, the date and time, the kind, the description, and the number of files that changed.

## Comparing with an earlier version

Edit it again. This time you mistype the name of a variable.

```console
$ echo 'export EDITRO=nvim' >> ~/.bashrc
$ mise dot save
mise history: saved checkpoint 3: edited ~/.bashrc
```

If you pass a checkpoint number to `mise dot history diff`, you can see what changed in that checkpoint. With `--patch`, the body of the diff is shown.

```console
$ mise dot history diff 3 --patch
diff --git a/home/.bashrc b/home/.bashrc
index 2490b88..018b73e 100644
--- a/home/.bashrc
+++ b/home/.bashrc
@@ -1,3 +1,4 @@
 export EDITOR=vim
 alias ll='ls -l'
 alias gs='git status'
+export EDITRO=nvim
```

The path is `home/.bashrc` because, inside the history repository, files from your home directory are stored under `home/`.

`mise dot history diff` without a number compares the last checkpoint with the current file. You can use it to check what you changed before you save.

## `mise dot rollback`: restore an earlier version

Undo the typo by restoring an earlier version.

```console
$ mise dot rollback --yes ~/.bashrc
~/.bashrc  write  a file 018b73e  a file 2490b88
mise history: rolled back ~/.bashrc to checkpoint 2; recorded as checkpoint 5, with checkpoint 4 holding the state before it
$ cat ~/.bashrc
export EDITOR=vim
alias ll='ls -l'
alias gs='git status'
```

If you do not specify a target, the newest saved version that differs from the current contents is chosen. Here, that is checkpoint 2. When you run it in a terminal, the changes are shown and you are asked to confirm. `--yes` skips that confirmation. To choose the version to restore, pass a checkpoint number, as in `--to 2`.

A rollback does not rewind the history; it adds a new checkpoint.

```console
$ mise dot history
5  2026-12-03 21:29  rollback         rollback: rolled back ~/.bashrc to checkpoint 2  1
4  2026-12-03 21:29  rollback-before  before rollback                                  -
3  2026-12-03 21:29  save             edited ~/.bashrc                                 1
2  2026-12-03 21:29  save             edited ~/.bashrc                                 1
1  2026-12-03 21:29  baseline         tracked ~/.bashrc                                1
```

Checkpoint 4 is the state just before the rollback. Before mise rewrites a file, it always saves the contents at that point. Even if you roll back while you have unsaved edits, those edits remain in checkpoint 4.

## `mise dot undo`: cancel the last operation

To cancel the rollback itself, use `mise dot undo`.

```console
$ mise dot undo --yes
~/.bashrc  write  a file 2490b88  a file 018b73e
mise history: undid rollback 5 (~/.bashrc); recorded as checkpoint 7, with checkpoint 6 holding the state before it
$ tail -1 ~/.bashrc
export EDITRO=nvim
```

You are back in the state that contains the typo. `mise dot undo` can cancel more than rollbacks. It can likewise cancel changes that `mise dot apply` and `mise bootstrap`, which appear later in this book, make to tracked files.

For the explanations that follow, restore checkpoint 2 once more.

```console
$ mise dot rollback --yes --to 2 ~/.bashrc
~/.bashrc  write  a file 018b73e  a file 2490b88
mise history: rolled back ~/.bashrc to checkpoint 2; recorded as checkpoint 9, with checkpoint 8 holding the state before it
```

## Saving automatically

It is easy to forget to run `mise dot save` after every edit. If you install a service called a watcher, a checkpoint is saved automatically each time a tracked file changes. Add the following to the global config.

```toml
[bootstrap.services.mise-history]
builtin = "history-watch"
```

Then install the service.

```console
$ mise bootstrap services apply
```

The watcher runs as a user service, without root privileges. On Linux it becomes a systemd user unit, on macOS a LaunchAgent, and on Windows a Task Scheduler task. You can tell whether it is running from the `Automatic capture` section of `mise dot status`.

The examples in this book were run in a container without systemd, so they use `mise dot save` without installing the watcher. You can also run `mise dot watch` in a terminal instead of making it a service.

## Tracking a directory

You can also pass a directory to `mise dot track` (`mise dot track ~/.config/nvim`). The files under it are tracked together. It is a good idea to add `--dry-run` first to check what will be included. Plugins, caches, and application state usually do not need to be in the history.

The following files are excluded automatically even when they are inside a tracked directory.

- Files whose names look like credentials, such as `id_ed25519`, `*.pem`, and `*token*`
- Directories that have their own `.git` (nested Git repositories)
- Files whose names end in `.local.toml`

**`mise dot track` saves the contents on the spot.** If you track a file that contains secrets by mistake, those values are already in a checkpoint. Even if you stop tracking with `mise dot untrack`, past checkpoints are not deleted. To delete them, use `mise dot history purge`, and recreate any credentials that may have leaked.

## Stopping tracking

To stop tracking, run `mise dot untrack ~/.bashrc`. The declaration is removed from the global config. The file stays as it is, and past checkpoints remain. In this chapter, you carry on with tracking still in place.

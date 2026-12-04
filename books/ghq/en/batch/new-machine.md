# Setting up the same repositories on another machine

When you move to a new machine, cloning the repositories again one by one takes effort. All you need to carry over is the list of repositories.

On the old machine, write the list to a file.

```console
$ ghq list > repos.txt
```

On the new machine, pass that file to `ghq get`.

```console
$ ghq get -P < repos.txt
```

If you want to clone over SSH, add `-p`.

```console
$ ghq get -P -p < repos.txt
```

`ghq get` decides where to put each repository from the settings in effect when you run it. Copy your root and per-URL root settings to `~/.gitconfig` on the new machine first. Bare repositories appear in the list with names ending in `.git`, so pass them separately with `--bare` (see "Excluding bare repositories" in [`-u` / `--update`: update repositories you have already cloned](../get/update.md)).

## What the list cannot carry over

Only what exists on the remote can be retrieved again from the list. Branches that exist only locally, uncommitted changes, and repositories with no remote do not carry over.

To carry those over as well, copy the whole root directory with a tool such as `rsync`. `ghq list` builds its list by walking the directories, so the copied repositories show up in the list as they are.

```console
$ rsync -a old-machine:ghq/ ~/ghq/
```

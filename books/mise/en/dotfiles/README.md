# dotfiles

Have you ever edited `~/.bashrc` and found that your shell would no longer start? You want to go back to yesterday's contents, but you have no backup. When you buy a new machine, you copy config files one by one from the old machine. The config files in your home directory (dotfiles) are used every day, yet they are often not managed as carefully as source code.

mise has two ways of handling dotfiles.

![Tracking keeps the file where it is and records its history. Deploying creates the files in your home directory from the files in a repository.](../images/dotfiles-two-ways.svg)

The first is tracking (track). You leave the file where it is and edit it as before. mise saves its contents at key points so that you can compare or restore them later. The history is stored in a Git repository that mise manages, and you do not need to commit anything yourself.

The second is deploying (deploy). You collect the source files of your config in one directory (usually a dotfiles repository) and, from there, link them into your home directory, copy them, or generate them from templates. This is similar to how you use chezmoi or GNU Stow.

| What you want to do | What to use |
|---|---|
| Keep editing an existing config file as it is, but be able to roll it back | Tracking (`mode = "track"`) |
| Manage config files in a repository and link them into the home directory | Deploying (`symlink`) |
| Deploy files that an application rewrites from a repository | Deploying (`copy`) |
| Create files whose contents differ from machine to machine | Deploying (`template`) |
| Add just a few lines to a file that other people or applications also edit | Partial edits (`line`, `block`) |

You can combine the two. If you are unsure, start with tracking: you can start without moving your existing files, and stopping is easy.

Both methods are declared in a section called `[dotfiles]`. The command is `mise dotfiles`, which you can shorten to `mise dot`. This book uses the short form.

## How this chapter proceeds

In this chapter and the next, [bootstrap](../bootstrap/README.md), you add config bit by bit on a single machine named `laptop`. Partway through, you also use a second machine, `desktop`. The machines run Ubuntu 24.04, and the login shell is bash.

At the start, `~/.bashrc` has only the following two lines.

```console
$ cat ~/.bashrc
export EDITOR=vim
alias ll='ls -l'
```

The history of dotfiles needs Git, so make sure it is installed (`git --version`).

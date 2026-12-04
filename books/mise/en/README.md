# Introduction

Have you ever cloned a repository and then worked through the "Setup" section of its README from top to bottom? You install Node.js with `nvm`, install Python with `pyenv`, copy `.env.example` and type `direnv allow`, then open the `Makefile` to find out how to run the tests. Each tool has its own config file, and if the steps for any one of them have gone stale, you find out only when you try them.

![Left: a separate config file for each tool. Right: everything in a single mise.toml.](images/before-after.svg)

mise brings three jobs together under one command and one config file: installing tools, setting environment variables, and running tasks. Write the tool versions, environment variables, and tasks that a project uses in its `mise.toml`, and anyone who clones it only has to run `mise install` and `mise run test`. The same mechanism extends to your whole machine, so you can also use it to manage dotfiles and to set up a machine down to its OS packages.

## Audience

This book is for developers who work on the command line and have used a language version manager (such as `nvm`, `pyenv`, or `asdf`) at least once. It assumes that you know how to write TOML and the basic Git operations.

## Version

The explanations and examples in this book are based on mise 2026.11.14, released on November 24, 2026. Check your version with `mise --version`.

mise is released almost every day. The tool versions that appear in the examples (such as Node.js 24.22.3) are the ones selected on the day the examples were run, so your machine will get different versions.

## Conventions

Command lines start with `$` to set them apart from their output. The examples use the login name `alice` and the home directory `/home/alice`.

```console
$ mise --version
2026.11.14 linux-x64 (2026-11-24)
```

The examples were run with a setting that avoids versions released less than seven days ago (`minimum_release_age` set to `7d`). That is why `minimum_release_age (7d)` appears in some of the output. The setting is explained in [`mise outdated` / `mise upgrade`: bring tools up to date](tools/upgrade.md).

## Reading this book

For everyday work, the [Basic usage](basics/README.md) chapter in Part 1 is all you need. You create a project and try tools, environment variables, tasks, and shell integration in turn.

Part 2 has one chapter per feature, and you can look things up where you need them. The first five chapters (tools, shell, environment variables, tasks, and config files) cover use within a project. The last two, [dotfiles](dotfiles/README.md) and [bootstrap](bootstrap/README.md), cover machine setup, and they are ordered so that you can follow along hands-on as you build up one machine's config.

Part 3 collects step-by-step procedures for specific situations: preparing a new machine, CI, Docker, and moving from other version managers.

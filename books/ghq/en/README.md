# Introduction

Can you say where every repository you have cloned lives? Some are under `~/src`, some under `~/work`, and others sit right in your home directory because you only meant to try them out. Unless you give it a destination, `git clone` creates the clone in the current directory, so where a repository ends up depends on which directory you happened to be in that day. After a few months, you end up cloning the same repository twice or searching for the one you want with `find`.

![Left: clones scattered across directories. Right: clones arranged by URL.](images/before-after.svg)

ghq is a command-line tool that decides where each repository lives from its URL. If you get `https://github.com/x-motemen/ghq`, the clone ends up at `~/ghq/github.com/x-motemen/ghq`. You no longer have to decide where things go, and once you know the URL, you know the directory.

## Audience

This book is for developers who use Git every day. ghq is written in Go, but you do not need to know Go to use it.

## Version

The explanations and examples in this book are based on ghq 1.12.0, released on November 3, 2026. You can check your version with `ghq --version`.

## Conventions

Command lines start with `$` to set them apart from their output. The examples use the login name `alice` and the home directory `/home/alice`.

```console
$ ghq root
/home/alice/ghq
```

## Reading this book

For everyday work, the [Quick tour](tour/README.md) chapter in Part 1 is all you need. Part 2 explains how `ghq get` works in detail and how to get many repositories at once through a pipe, and Part 3 explains how to narrow down the output of `ghq list`. Part 4 collects the tasks that manage where repositories live, such as configuring roots, moving existing clones, and creating and removing repositories. From Part 2 on, you can go straight to the topic you need.

# Introduction

You built servers and a network by clicking through a console to test something. When the test is over and you try to clean up, you cannot remember everything you created. Whatever you missed keeps costing money, even if nothing uses it.

If you write down what to build in files, this problem does not arise. Terraform builds what the files describe and keeps its own record of what it built. To clean up, it deletes everything in that record. A change follows the same flow: you edit the files and run Terraform, and before it does anything it lists only the differences between the files and what actually exists.

![Building through a console leaves the record of what you created only in people's memory. Writing configuration files and building with Terraform records what you created as state](images/before-after.svg)

Terraform itself knows nothing about individual services. A separate component called a provider handles the differences between services. Checking how Terraform works does not require a real cloud. The examples in this book act on things that stay on your machine, such as local files, random values, and timestamps, so you can reproduce them without a cloud account.

This book explains features by what you want to do, such as "create several of the same thing" or "keep a password out of the state".

## Who this book is for

This book assumes you have run commands in a shell and edited text files. You need no cloud knowledge. The language you write configuration in (HCL) is explained from scratch in Part 2. If you have used Terraform before, use the table in "How to read this book" below to jump to what you need.

## Target version

The explanations and examples in this book are based on Terraform 1.17.3 (released on December 2, 2026). You can check your own version with `terraform version`.

The examples were run in an Ubuntu 24.04 Docker container (`linux_amd64`) with the executable that HashiCorp distributes. The provider versions are listed in the table under "What the examples use" below. When newer versions come out, the output may change slightly. [The lock file and upgrades](providers/lock.md) explains how to pin versions.

## Notation

Input lines of commands start with `$` to set them apart from output. The examples use `alice` as the login name and `/home/alice` as the home directory. Preparation that is not the point of an example, such as the `terraform init` you run first in a new directory, is left out in some places. When you try an example yourself, make sure `terraform init` has been run.

```console
$ terraform version
Terraform v1.17.3
on linux_amd64
```

Terraform adds color even when its output goes to a pipe or a file. The output shown in this book has the color control characters removed. Most of the examples that pass output to `grep` or `sed` carry `-no-color` so that the control characters do not get mixed in. You do not need it when you run a command directly in a terminal. In examples with long output, we narrowed it down with `grep` or `sed` to the lines worth looking at, or cut the middle with `...`.

## What the examples use

What the examples build is local files, names made from random values, and timestamps. The providers and versions are as follows.

| Provider | Version | Used in the examples for |
|---|---|---|
| `terraform` (built in) | Same as Terraform | `terraform_data`. It holds a value without creating anything. Used to watch how value changes and replacements behave |
| `hashicorp/random` | 3.9.1 | `random_pet` (a random name), `random_integer`, `random_password` |
| `hashicorp/local` | 2.9.1 | `local_file` (a file) |
| `hashicorp/time` | 0.14.2 | `time_sleep` (waiting), `time_static` (a record of when something was created) |
| `hashicorp/null`, `tls`, `http`, `external`, `archive` | 3.3.2, 4.4.2, 3.6.3, 2.4.2, 2.8.1 | Each is used on one page |

The examples that change where state is stored use the `local`, `pg` (PostgreSQL), and `http` backends. PostgreSQL is version 18.7, started in Docker for testing. The server behind the `http` backend is a small server written in Python.

## How to read this book

If you are new to Terraform, start with [Basic usage](basics/README.md) in Part 1 and run through `init`, `plan`, `apply`, and `destroy` once. Then learn how to write configuration in Part 2. From Part 3 on, you can look things up as you need them. Once you know how state works, you can see what `plan` compares with what, so read [State](state/README.md) in Part 4 early.

| What you want to do | Where to read |
|---|---|
| Create several of the same thing | [`count` / `for_each`: create several of the same thing](resources/count-for-each.md) |
| Keep passwords and keys out of state and logs | [Handling sensitive information](secrets/README.md) |
| Split a configuration into parts | [Modules](modules/README.md) |
| Share state with a team | [`backend`: change where state is stored](state/backend.md) |
| Rename a resource, stop managing it, or replace it | [Restructuring state](refactor/README.md) |
| Inspect a plan in CI | [Inspect a plan with `jq` and stop CI](recipes/plan-guard.md) |
| Look up environment variables or configuration files | [Environment variables](appendix/env.md), [The CLI configuration file](appendix/cli-config.md), [Files in the working directory](appendix/files.md) |

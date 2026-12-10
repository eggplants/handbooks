# Introduction

On your home server, the directories where you have run `docker compose up -d` have grown to three. You remember doing the same on a test machine at work. To find out which host is still running which stale image, you have to connect over SSH and compare `docker ps` and `docker images` one host at a time.

Arcane is a server that manages Docker hosts like these from a web interface. It lists containers, images, volumes, networks, and Compose projects and lets you operate on them, and it can handle several hosts together. It also detects image updates, syncs with Git, takes backups, sends notifications, and applies permissions per user. This book explains how to use it, with output from commands that were actually run.

The book was not written by Arcane's author, and it is not a translation of the documentation. It is based on reading the source and running Arcane in containers. Anything confirmed only in the source is marked "confirmed in the source", and anything that was not run is marked "not tested".

## Who this book is for

The book assumes you know the basics of Docker and Compose. It uses the difference between `docker run` and `docker compose up`, volumes, and port publishing without explaining them. You do not need to know Arcane.

You can start from the situation you are in.

| What you want to do | Where to read |
|---|---|
| Install Arcane and log in | [Installing Arcane](intro/install.md), [First login and the administrator password](intro/first-login.md) |
| Run your first container | [Run your first project](basics/first-project.md) |
| Add more hosts | [Manage other hosts](agents/README.md) |
| Learn about image updates, or apply them automatically | [Detect image updates and apply them](updates/README.md) |
| Sync with a Git repository | [Sync with a Git repository](gitops/README.md) |
| Take backups | [Backup destinations and the recovery key](backups/README.md) |
| Get notifications | [Receive notifications](notify/README.md) |
| Operate Arcane from CI | [Trigger Arcane from outside with webhooks](notify/webhooks.md) |
| Operate containers and images from the screen | [Operate containers](containers/README.md), [Pull and build images](images/README.md) |
| Find out what happened | [Find out what happened](events/README.md) |
| Let other people use it | [Users and permissions](access/README.md) |
| Operate it from scripts | [Operate with the CLI](cli/README.md) |
| Serve it at a public URL | [Put Arcane behind a reverse proxy](ops/README.md) |
| Learn which connections it makes on its own | [Connections Arcane makes on its own](ops/privacy.md) |
| Check images for vulnerabilities | [Scan for vulnerabilities](ops/vulnerability.md) |
| Move Arcane to a newer version | [Upgrade Arcane](ops/upgrade.md) |
| Set options with environment variables | [Environment variable reference](appendix/env.md) |

## Conventions

In a command example, a line that starts with `$` is a command and the lines after it are its output. The output is exactly what the command printed. Values that change every time, such as IDs and times, are left as they were when the example ran. You will see different values in your environment.

The example user is `alice`, and the home directory is `/home/alice`. The host that runs the manager is called `docker01`, and the host that runs an agent process is called `docker02`. Internal registries and repositories are named `acme`.

Menu and field names are written in quotation marks, as they appear in Arcane's English interface, like "Settings". The screenshots were taken with the interface set to Japanese, so many of the labels in them are in Japanese, and some remain in English.

Screen operations are described as they were confirmed in the source and on a running instance. Anything confirmed with the CLI or the API, which have no screen, says so.

## Target version

This book covers Arcane 3.2.1, released on November 30, 2026. The CLI, `arcane-cli`, is also 3.2.1. The examples ran on Docker Engine 29.10.1.

Both hosts are Docker hosts created inside Docker. `docker01` runs the manager and the CLI, and `docker02` runs the agent.

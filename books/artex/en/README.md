# Introduction

Most of the work in a penetration test is reading, thinking, and typing the next command. You scan the ports, run a different tool for each service you find open, read the output to decide the next move, and run another tool. How far would it get if you handed that loop to LLM agents? In an experimental environment that you set up yourself, you can find out.

![Left: a manual assessment in which a person reads the output and decides each next move. Right: ARTEX, where you hand over a goal and watch the agents work](images/before-after.svg)

ARTEX hands that loop to LLM agents and runs a penetration test autonomously. You write a goal such as "investigate this target in this range". The agents break the goal into investigation steps, run real tools such as `curl` and `nmap`, and record the assets and vulnerabilities they find. Your job changes to watching the progress, giving instructions when needed, and deciding whether to allow a risky operation.

**Use ARTEX only in an environment that you set up yourself and isolated from the outside.** The Usage Notice that the login screen asks you to accept limits permitted use to learning, research, and code review in an isolated environment you built yourself. It lists scanning other people's systems, real penetration tests, and use in production environments as prohibited. Probing a target without permission can be illegal in itself. The examples in this book were run inside a Docker network that cannot reach the outside, and only against harmless servers prepared for them.

## Audience

This book is for readers who want to try and learn how autonomous penetration testing works in an isolated environment of their own, and for readers on the defending side who want to find its traces. If you have started containers with Docker and know the basics of HTTP and DNS, you can follow it. Penetration-testing terms are explained where they first appear.

## Target version

The descriptions and examples in this book are based on ARTEX global edition 0.3.15-global.1 (released October 13, 2026). You can check the version you have in the right side of the bar at the top of the screen and in the `ARTEX 0.3.15-global.1 backend listening` line of the startup log.

## Conventions

Command input lines start with `$`, which distinguishes them from output. ARTEX runs in a container named `artex` (when started with `docker run --name artex`; with Compose, use the service name `artex`, as in `docker compose logs artex`), and the URL of the screen is `http://127.0.0.1:8787`.

```console
$ docker logs artex 2>&1 | grep 'backend listening'
2026/12/09 20:30:48 ARTEX 0.3.15-global.1 backend listening on :8787 (data=/app/data, workers=3)
```

The screens are used in the English display (the default). Menu and item names are written as they appear on the screen, in quotation marks, as in "Tasks". ARTEX 0.3.15-global.1 has no Japanese display; you choose the screen language from English, Korean, Chinese, and Spanish. In the server log, the startup and authentication lines are in English, and the lines that show task progress are in Chinese. The wording of the startup banner is Korean.

The company in the examples is a fictional one, `acme`, and the target is `acme-shop`, a small web server written for the examples. The LLM responses shown here come not from a real model but from a stub that answers according to a fixed script. What the agents write and what the findings contain differ from what a real model would produce. To run the stub yourself, see [Check the screens and the flow without a model](recipes/stub-llm.md).

## How to read this book

Start the server by following [Installing ARTEX](intro/install.md) in Part 1, then run your first task and read the findings in the [Basic usage](basics/README.md) chapter. That gives you the whole picture of ARTEX. Read [How an investigation proceeds](how/README.md) in Part 2 when you want to know what the agents are doing. Part 3 follows the screen's sidebar, so you can look up the section for the screen you want to use.

Part 4 covers the settings and updates for running ARTEX as a long-lived server. Part 5 is material for the side that ARTEX probes, and it collects ways to find its traces. Read the recipes in Part 6 and the appendices when you need them.

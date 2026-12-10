# Summary

- [Introduction](README.md)

## Part 1: Introduction

- [Overview](intro/README.md)
  - [What ARTEX is](intro/what-is-artex.md)
  - [Permitted use](intro/authorized-use.md)
  - [Operating environment](intro/requirements.md)
  - [Installing ARTEX](intro/install.md)
- [Basic usage](basics/README.md)
  - [First-time setup: set the administrator password](basics/setup.md)
  - [LLM: register a model connection](basics/llm.md)
  - [Tasks: run your first investigation](basics/first-task.md)
  - [Findings: read the findings and the report](basics/read-results.md)

## Part 2: How it works

- [How an investigation proceeds](how/README.md)
  - [Agents: LLMs split by role](how/agents.md)
  - [Two graphs: the exploration record and the asset map](how/graphs.md)

## Part 3: Using ARTEX

- [Tasks](tasks/README.md)
  - [Creating a task: goals, scope, constraints](tasks/create.md)
  - [The task screen: follow the progress](tasks/detail.md)
  - [Chat: instruct a running task](tasks/chat.md)
  - [Pause, resume, delete, and archive](tasks/control.md)
- [Findings and evidence](results/README.md)
  - [Findings: organize the findings](results/findings.md)
  - [Reports: a report per finding](results/reports.md)
  - [Traffic: record traffic as evidence](results/traffic.md)
  - [Tool runs and LLM records: investigate what happened afterwards](results/audit.md)
- [Assets](assets/README.md)
  - [Assets: list what was found](assets/assets.md)
  - [Asset blocking: exclude targets you must not touch](assets/blocking.md)
- [LLM](llm/README.md)
  - [LLM profiles: a connection per model](llm/profiles.md)
  - [Pool, retries, and rate limits](llm/pool.md)
- [Safeguards against risky operations](safety/README.md)
  - [Intercept rules: stop a tool run and check it](safety/intercept-rules.md)
  - [Approvals: answer a request that waits for approval](safety/approvals.md)
- [Extensions and notifications](extend/README.md)
  - [Agents: tune prompts and tools](extend/agents.md)
  - [Skills, MCP, and Tools: add tools](extend/skills-mcp-tools.md)
  - [Notifications: tell the outside world about results](extend/notify.md)
- [System](system/README.md)
  - [System settings: global defaults](system/settings.md)
  - [Logs: read the server log](system/logs.md)
  - [Workspace: work with the working files](system/workspace.md)

## Part 4: Operations

- [Operations](ops/README.md)
  - [Restricting access: bind address and CORS](ops/network.md)
  - [Data and backups](ops/backup.md)
  - [Updating: self-update and rollback](ops/update.md)
  - [When you forget the password](ops/password.md)

## Part 5: For defenders

- [Finding ARTEX's traces](defense/README.md)
  - [What ARTEX leaves on a target](defense/traces.md)
  - [Sigma and Suricata rules](defense/rules.md)
  - [The host triage script](defense/triage.md)

## Part 6: Recipes

- [Create a task from the API with `curl` and `jq`](recipes/api-task.md)
- [Build a closed lab with `docker network create --internal`](recipes/isolated-lab.md)
- [Connect an OpenAI-compatible local model](recipes/local-llm.md)
- [Check the screens and the flow without a model](recipes/stub-llm.md)

## Appendix

- [Environment variables](appendix/env.md)
- [Ports and files](appendix/ports-files.md)
- [Setting keys](appendix/settings.md)
- [API routes](appendix/api.md)

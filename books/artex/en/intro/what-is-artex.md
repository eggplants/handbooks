# What ARTEX is

ARTEX is a system in which LLM agents carry out a penetration test autonomously. You write a task and its goals on the management screen, and the agents plan the investigation, actually run tools such as `curl` and `nmap`, and record the assets and vulnerabilities they find in PostgreSQL. The backend is written in Go, and the screen, built with Next.js, is embedded in the binary with `go:embed`. The license is AGPL-3.0.

## Upstream and the global edition

ARTEX was created by the GitHub account Autumn-27. The upstream repository `Autumn-27/ARTEX` had disappeared from GitHub at the time of writing. Software Heritage keeps a snapshot from October 7, 2026. The upstream screens and prompts were in Chinese.

The global edition this book covers ([jiwoochris/artex-global](https://github.com/jiwoochris/artex-global)) is derived from upstream 0.3.15. The changelog of 0.3.15-global.1 says it does not change the agents' features. The derived edition adds the following three things.

| What it adds | Details |
|---|---|
| Multiple languages | You can choose the language of the screen and of the text the agents show to people from English (the default), Korean, Chinese, and Spanish |
| Protection of the first-time setup | A setup token, a default bind to 127.0.0.1, a CORS allowlist, and invalidation of tokens when the password changes |
| Material for defenders | A defense and detection guide, Sigma and Suricata rules, a list of indicators, and a simple host triage script |

The output language is specified by one sentence appended to the end of each agent's prompt. The main body of the prompts used for decisions is unchanged from the upstream language.

This book is an unofficial handbook and has no connection to the upstream author or to the maintainer of the global edition.

## What ARTEX does

When you run a task, the goals are organized first, and then the directions to investigate are decided. A worker investigates each direction with tools, and the results are recorded as facts and findings. Each time the records grow, the next direction is decided, and this continues until the goals are judged to be met. When a finding is found, a separate agent writes a report. You can add instructions at any point in this flow. [How an investigation proceeds](../how/README.md) explains the details.

The terms that appear on the screen and in the records are listed in a table first.

| Term | Name on screen | Meaning |
|---|---|---|
| Task | Tasks | One investigation. The unit that bundles goals, scope, constraints, and records |
| Goal | Goal | What the task wants to achieve. The investigation continues until the goal is judged to be met |
| Intent | Intent | A direction to investigate next, decided by the planner. Each one is handled by a single worker |
| Fact | Fact | An observation that a worker confirmed |
| Finding | Findings | A vulnerability or problem that was found |
| Asset | Assets | Records of domains, IP addresses, services, apps, and endpoints. Shared across tasks |
| Hint | Hint | A clue that a person gives to an agent |

## The LLM makes the decisions

**The LLM makes every decision in ARTEX.** The model splits the goals, decides the next direction to investigate, and writes the commands passed to the tools. Giving it the same goal does not produce the same steps every time. The quality of the result depends on the capability of the model, and API charges accrue in proportion to the number of calls. The dashboard's "Token usage" shows token consumption. The README recommends using the latest, most capable model.

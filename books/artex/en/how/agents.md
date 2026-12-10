# Agents: LLMs split by role

ARTEX does not have one all-purpose agent. Its agents are split by role, and each role reads a different prompt and can use different tools. Open "Agents" in the sidebar, and eight of them appear in the list.

![The Agents page. Goal Decomposition, Planning, Main, Execution, Auto, and Penetration Test are marked Built-in, and 보고서 작성 and Vulnerability Retest are marked Custom](../images/screen-agents.png)

| Name on screen | Identifier | Responsibility |
|---|---|---|
| Goal Decomposition | `goals` | Splits the penetration test's goal into several goals that can each be verified independently |
| Planning | `planner` | Reads the situation and adds intents only when there is a new direction that has not been investigated. It also judges whether the goals are met. One planning loop runs per task |
| Execution | `worker` | Takes one intent and carries it out, writes the facts and vulnerabilities it found back to the graph, and finishes |
| Main | `mainagent` | The point of contact with people. It watches the progress and turns a person's intent into hints or high-priority intents |
| 보고서 작성 | `reporter` | Runs automatically when a finding is recorded, examines the evidence and the course of execution, and writes a detailed report on that finding in Markdown |
| Vulnerability Retest | `retester` | A person starts it from the finding's detail screen. It reads the original evidence and leaves an independent retest conclusion |
| Auto | `auto` | Helps operate ARTEX. It manages tasks and assets with tools, and can also create skills, custom tools, and MCP servers |
| Penetration Test | `pentest` | A standalone agent that handles everything by itself, from reconnaissance through attack-surface discovery, deep probing, and verification to the summary |

"보고서 작성" appears with its Korean name and description, which do not change even if you set the screen language to English. This agent and "Vulnerability Retest" carry the mark "Custom" instead of "Built-in".

The top five (Goal Decomposition, Planning, Execution, Main, and 보고서 작성) run inside the task's flow. A person calls the other three when needed. Adding roles and editing prompts are explained in [Agents: tune prompts and tools](../extend/agents.md).

## The planning role and the execution role

The planner reads the records that the execution role wrote back and thinks about the next move. The tools for adding an intent (`add_intent`), stopping a worker (`kill_work`), changing how a worker proceeds (`steer_work`), and presenting evidence that a goal is met (`prove_goal`) are given to the planner. The tools given to workers do not include them.

A worker investigates the intent it is given. It runs commands in a shell, reads and writes files, fetches web pages, registers assets (`insert_assets`), records confirmed observations as facts (`record_fact`), and reports the problems it finds as findings (`report_finding`). By default, three workers of the same task run side by side. You can change the number with "Task parallelism" in [System settings: global defaults](../system/settings.md). The new number applies only to tasks that start afterwards.

## When the planner wakes up

The planner wakes up for two reasons.

- Events such as a worker finishing, a finding being recorded, a worker being stopped, a task being resumed, or the time for the first plan arriving. The log shows `规划中…(edge 触发)`. If events pile up in a short time, they are combined into one planning round.
- A set time passing with nothing happening. The planner wakes at the interval of "Planner heartbeat" that you set when creating the task (the default is 10 minutes, and the minimum is also 10 minutes). It is there to prevent a deadlock and to check on the workers that are running.

## How far it is automatic

When no goals remain and no intents are running, the task becomes `Done` right away. The same happens when the planner judges that the goals are met. The LLM makes that judgment, so a task can become `Done` with insufficient evidence. After it finishes, read the evidence yourself, as described in [Findings: read the findings and the report](../basics/read-results.md).

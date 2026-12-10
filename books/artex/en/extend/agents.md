# Agents: tune prompts and tools

A line, "Write the report in English.", was added to the end of the reporter's prompt, and a new task was run. The LLM record of the reporter session in that task contained the added line, and the earlier reporter record did not. An agent's settings take effect from the next session after you save them.

"Agents" in the sidebar is the screen that holds these settings.

## The eight agents

![The Agents page. Eight cards line up, each showing the name, the key, a Built-in or Custom badge, the description, and the numbers of MCP, Skill, and Tools](../images/screen-agents.png)

Eight agents are built in from the start. Six have the badge "Built-in", and reporter and retester show "Custom". The numbers under a card, such as `MCP 0`, `Skill 1`, and `Tools 12`, are the numbers of MCP servers, skills, and tools tied to that agent.

| Key | Name on screen | Role | Tools |
|---|---|---|---|
| `goals` | Goal Decomposition | Splits the investigation's purpose into small goals that can each be verified independently | 2 |
| `planner` | Planning | Reads the situation and decides goals, and adds an exploration intent only when there is a truly new direction | 20 |
| `mainagent` | Main | The point of contact with people. It watches the progress and turns a person's intent into a hint or a high-priority intent | 21 |
| `worker` | Execution | Takes one intent and carries it out, writes the facts and vulnerabilities it found back to the knowledge graph, and stops | 12 |
| `auto` | Auto | Assists with operating the platform. It operates tasks and assets, and can also create and change skills, custom tools, and MCP | 26 |
| `pentest` | Penetration Test | Does reconnaissance, attack-surface discovery, deep attacks, verification, and the summary all in one agent | 6 |
| `reporter` | 보고서 작성 | Wakes automatically when a vulnerability is registered, examines the evidence and the course of execution, and writes a Markdown report | 12 |
| `retester` | Vulnerability Retest | Started by hand from a finding's detail. It reads the original evidence and saves an independent retest conclusion | 2 |

Only `reporter` has its name and description in Korean on the screen. The prompts of all the agents are written in Chinese.

## The settings sheet

Press a card, and a sheet opens from the right. It has five tabs, "Settings & prompt", "Wrap-up prompt", "MCP", "Skill", and "Tools", and custom agents get "Triggers" in addition.

![The editing sheet for Execution. At the top are the fields Default model, Max turns, Run time, Web search, and Interactive shell, followed by a list of variables and the Chinese prompt](../images/screen-agent-editor.png)

The upper half of "Settings & prompt" holds the execution settings.

| Field | Meaning |
|---|---|
| Default model (LLM config) | The profile pinned to this agent. It takes effect after you press "Save settings". The order of priority is the binding to the agent, then the specification of a task or session, then the globally active profile. The details are in [LLM profiles: a connection per model](../llm/profiles.md) |
| Max turns | The maximum number of turns that one run can go through. 0 means unlimited |
| Run time | The maximum number of seconds for one run. 0 means unlimited |
| Web search | You cannot turn it on until you enable a search backend in "System settings" |
| Interactive shell | If turned on, the five tools `shell_open`, `shell_send`, `shell_read`, `shell_close`, and `shell_list` let it run interactive programs such as msfconsole, ssh, and REPLs on a persistent PTY |

The initial values are as follows. For all eight, Max turns is 0 and Web search is off. Run time is 0 (unlimited) only for `pentest` and 1200 seconds for the others. Interactive shell is on for `planner`, `mainagent`, `worker`, `auto`, and `pentest`, and off for `goals`, `reporter`, and `retester`.

## Rewrite the prompt

The lower half of the sheet is the body of the prompt. Above the body are the variables you can use. If you click one, it is inserted at that place. At run time, ARTEX replaces each variable with its actual value. For `worker`, the following four can be used (of these, `WorkerName` is never filled in by ARTEX, according to the source, and comes out empty).

```text
{{.ProxyAddr}}  {{.WorkerName}}  {{.Now}}  {{.DataDir}}
```

If you press "Preview render", you can see the result with example values in the variables. If you save with "Save as new version", a new version is created and appears in "Version history". From the history, you can compare a version with the current one with "Compare with current version", and bring it back to the editor with "Load into editor".

With the API, pass `Template` and `Note` to `PUT /api/agents/{key}/prompt`. The response is the number of the version that was created.

```console
$ P=$(curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/agents/reporter | jq -r .prompt)
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/agents/reporter/prompt \
    -d "$(jq -n --arg t "$P"$'\n\n''Write the report in English.' '{Template:$t, Note:"doc test: English report"}')"
{"version":2}
```

Whether the added line took effect was checked in the next session's LLM record. When the task is run, the reporter works in a session such as `conv-31`. You count whether the line is in the body of that record.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/llm/records/223 \
    | jq -r '[.. | strings] | map(select(test("Write the report in English"))) | length'
2
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/llm/records/212 \
    | jq -r '[.. | strings] | map(select(test("Write the report in English"))) | length'
0
```

Record 223 is the reporter session after the rewrite. The line was in two strings of the record, so the count was 2. Record 212 is the session before the rewrite, and the count was 0.

"Restore default" can be used only with agents that have a built-in default text. reporter is a custom agent, so the API refused with "This agent has no built-in default prompt, so it cannot be restored". To go back, call up the first version in the history (its note is `内置默认`) with "Load into editor" and save it again as a new version. Versions only pile up and do not disappear.

reporter's default prompt is in Chinese, and it specifies the language of the report with `全程中文` (all in Chinese). The language of the report, however, is decided by the output language in System settings (`output_language`): ARTEX appends to the end of the prompt a language instruction that the prompt body cannot override (according to a comment in the source). So rewriting the prompt should not change the language, but what a real model does was not checked with the stub.

## The wrap-up prompt

The "Wrap-up prompt" tab holds the sentence that the system inserts when an agent ends because of a timeout or because it used up its turns. After it is inserted, one final round runs. By default, the agent first writes back what it found but has not yet saved, and next produces a one-sentence summary. With "Wrap-up rounds", you can change the number of these final rounds. If it is 0, the built-in default number is used.

There is also a separate sentence for when the whole task ends on a timeout ("Task timeout wrap-up"; only `worker` and `planner` have it). According to the screen's description, this one can aim in the opposite direction from the per-turn sentence. For example, the planner is told by the per-turn sentence to "keep planning without stopping", but by the task timeout to "stop on time and make a final judgment".

## The MCP, Skill, and Tools tabs

The three tabs choose what to show to that agent.

- "MCP": the MCP servers to show.
- "Skill": the skills to show.
- "Tools": the built-in tools to tie. The tool names and their Chinese descriptions line up, and only the tools you check are given to that agent (the base tools `Read`, `Write`, `Edit`, `MultiEdit`, `LS`, `Glob`, `Grep`, and `Bash` are always given, whether checked or not). A tool with the "Traffic" badge cannot be used unless traffic recording is on ("Traffic capture must be enabled").

What each of them contains is explained in [Skills, MCP, and Tools: add tools](skills-mcp-tools.md).

## Start an agent with a trigger

A custom agent wakes up on its own when a condition is met. You decide the conditions in the "Triggers" tab. Each time a condition is met, one new session is created and runs.

![The Triggers tab of reporter. At the top are the fields Run mode, Merge mode, and Max concurrent runs. Below them are checkboxes for six conditions and an Add trigger button, and one Tool call item appears under Existing triggers](../images/screen-agent-triggers.png)

There are six conditions for starting.

| Condition | When it fires |
|---|---|
| Scheduled trigger | Each time the interval you set (in seconds) comes |
| Trigger on vulnerability found | When a vulnerability is found |
| Trigger on goal met | When a goal is met |
| Trigger on task timeout | When a task times out |
| Trigger on tool call | Each time the chosen tool finishes a call (choose one or more) |
| Trigger on task creation | When a task is created |

For each condition, you write the message to send to the agent. After that message, the system appends the related task, vulnerability, goal, or tool arguments and return value.

With "Post-trigger handling policy", you decide how to handle triggers that fire at the same time. "Run mode" is `Serial` (one at a time, in order) or `Parallel` (in parallel, one session each). With `Serial`, you choose "Merge mode" from `Merge by task` (combine the triggers of the same task into one), `Merge all into one` (combine all waiting triggers into one), and `No merging` (do not combine). With `Parallel`, "Max concurrent runs" is the cap, and anything over it waits for a free slot.

reporter has exactly one trigger. It fires on a tool call, the only tool it watches is `report_finding`, and it is set to `Parallel`, 5 in parallel, and no merging.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/agents/reporter/triggers \
    | jq -c '.triggers[0] | del(.tool_call_message) | del(.interval_message,.finding_message,.goal_message,.task_timeout_message)'
{"id":1,"agent_key":"reporter","enabled":true,"interval_sec":0,"on_finding":false,"on_goal_met":false,"on_task_timeout":false,"on_tool_call":true,"on_task_create":false,"task_create_message":"","tool_names":["report_finding"]}
```

The message (`tool_call_message`) is left out. It is written in Chinese, with steps, and says roughly: "A `report_finding` was just registered. Read `finding_id` and `finding_node_id` in the returned JSON, examine the evidence, and save the report with `update_finding_report`." If you do not want reports written automatically, turn this trigger's toggle off.

## Add an agent

Press "New agent" to create a custom agent. You enter a key, a name, and a description. The key is an internal identifier and cannot be changed later. Start it with a lowercase letter, and use only lowercase letters, digits, and underscores. With the API, it is `POST /api/agents`.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/agents \
    -d '{"key":"lab_helper","name":"Lab helper","description":"Answers questions about the lab target."}'
{"id":"9","key":"lab_helper","name":"Lab helper","description":"Answers questions about the lab target.","role":"assistant","builtin":false,"enabled":true,"max_turns":0,"run_seconds":1200,"web_search":false,"interactive_shell":false,"llm_profile_id":null,"trigger_run_mode":"serial","trigger_merge_mode":"all","trigger_max_parallel":5,"mcp_count":0,"skill_count":0,"tool_count":0}
```

A newly created agent still always has the base tools (`Read`, `Write`, `Edit`, `MultiEdit`, `LS`, `Glob`, `Grep`, `Bash`). The "Tools" tab ties only ARTEX's own tools (`add_intent`, `report_finding`, and so on), and the base tools cannot be removed there. An invalid key is refused with `key must start with a lowercase letter and may contain only lowercase letters, digits, and underscores`.

## What to know

- A prompt rewrite takes effect from new sessions after you save.
- The prompts of the built-in agents are in Chinese. When you rewrite one, write in a language the model can read.
- A `pentest` agent with "Run time" set to 0 does not stop on time. It runs from a conversation, not a task, so pausing a task does not stop it. To stop it, stop it from its conversation, or set a timeout separately.

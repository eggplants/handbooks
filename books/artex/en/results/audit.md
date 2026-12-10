# Tool runs and LLM records: investigate what happened afterwards

When you think a finding's evidence is weak, what you want to know next is what the worker that produced it actually ran and what it sent to the model. The server log shows the progress of a task as one Chinese line at a time, but in this verification neither the contents of commands nor the input to the model appeared in it. The screens for reading those two afterwards are "Tool runs" and "LLM records". The former is always recorded, and the latter is off by default.

## Tool runs: read the tool executions

Open "Tool runs" in the sidebar, and under the heading "Tool execution", the executions of tools that agents called appear, newest first. Not just commands such as `Bash`, but all tools that were called within a task are covered, including the planner's `add_intent`, a worker's `record_fact` and `report_finding`, and the Main agent's `add_hint`. Tools that the report-writing agent or the retest agent called inside a conversation go into another table (`conversation_activities`) and are not listed here (according to the source).

![The Tool execution page. It has columns for time, task, worker, tool, input, and status, and calls by planner, work#3, and mainagent are listed](../images/screen-tool-runs.png)

The table's columns are time, task, worker, tool, input, and status. The worker column shows the role that made the call, such as `planner`, `work#3`, and `mainagent`. The status shows whether the tool returned success (`Success`) or failure (`Failed`). The input column shows only the first line of the input. For a tool that takes JSON, it shows only `{`, so open the row to check.

Above the table are the following controls.

| Control | What it does |
|---|---|
| Search tools / arguments… | Searches tool names and input contents |
| Task ID | Filters by task number |
| Statistics | Totals the filtered result by tool |

Press a row, and the detail opens from the right.

![Tool execution details. For a report_finding call, Input shows the JSON input, and Output shows the reply that the finding was recorded](../images/screen-tool-runs-detail.png)

"Input" is the whole set of arguments passed to the tool, and "Output" is the string that the tool returned. The reply from `report_finding` in this example carries a note in Chinese saying that `evidence_status` is `not_bound` and that automatic binding is off. The setting for tying traffic is in [Traffic: record traffic as evidence](traffic.md).

Press "Statistics", and the number of calls and the number of failures per tool appear, with percentages.

![Tool call statistics. 9 kinds of tools, 90 calls, 2 failures. Bash is the most frequent with 12 calls, followed by add_intent, add_task_scope, record_fact, and others with 11 each](../images/screen-tool-runs-stats.png)

A `Failed` mark is attached to a call for which the tool returned a failure. This environment had a case where a task was paused and a running `Bash` was interrupted, and its output was `tool execution interrupted`.

This screen is the first clue when you doubt a finding. If a finding's evidence is only the string that the worker pasted, compare it here with the input and output of the `Bash` call at the same time. Did the worker actually run the command written in the evidence? Does the output match the string in the evidence?

With the API, `GET /api/commands` (the list) returns `{commands,total}` and `GET /api/commands/stats` (the totals) returns `{stats}`. You can pass `task` (the task number) and `q` (search) to both. Only the list reads `page` and `size`.

## LLM records: read the exchanges with the model

From the records of tool runs, you can tell what the worker did. Why it did so, you cannot tell without reading the input to the model and the model's response. "LLM records" in the sidebar is a screen that records LLM calls one by one. This recording is off by default. If you switch the toggle above the table to "Recording", calls from then on are kept.

![The LLM Records page. Calls are listed in columns for time, task, worker, profile, model, latency, tokens, and status. If you open a row, Request and Response appear below it](../images/screen-llm-records.png)

The table's columns are time, task, worker, profile, model, latency, tokens (input and output), and status. The following controls let you filter and organize the records.

| Control | What it does |
|---|---|
| Search Session ID | Searches by session identifier |
| Model | Filters by model name |
| Select a task… | Filters by task |
| Delete task conversations | Deletes all the records of the chosen task |
| Recording | Turns recording on and off |

The session identifier shows where a call came from. The task's planner is `exp17-planner`, and a worker is like `exp17-worker-i111`, one per intent. Calls from conversational agents, such as the agent that writes reports and the retest agent, take the conversation number, as in `conv-16`. Conversational calls are not tied to a task, so their "Task" and "Worker" columns show `-`.

If you press a row, "Request" and "Response" appear below it. "Request" is the form that ARTEX normalizes and keeps, and it holds the system prompt (`system`), the exchanges so far (`messages`), and the names of the tools available (`tools`) with their count (`tools_count`). In a worker's call, there were 30 tool names. The tool definitions are not in "Request". The system prompt is in Chinese. If you press "Raw" at the top right, the HTTP body actually exchanged with the model's provider appears, and the tool definitions are there. Records made before this feature was added have no "Raw" record.

For "Delete task conversations", you choose a task and then press it. The confirmation dialog says "Permanently deletes all LLM call records for this task (including raw requests/responses). This action can't be undone."

## What to know

The LLM records keep, as they are, the body that was sent to the model. Responses from the target, the contents of files that the worker read, and information about the assets found can be included. If you handle information that must not leave, do not turn recording on, or delete that task's records once you have finished checking. What is recorded is the HTTP body exchanged with the model's provider (according to a comment in the source), and the API key string of the test environment was not in any of the 5 records that were checked.

The records are saved in the PostgreSQL table `llm_records`. When you archive a task, its records go into the archive too ([Pause, resume, delete, and archive](../tasks/control.md)). When you delete a task, if you tick the "LLM request/response records" checkbox, the records are deleted along with it.

Records of conversation calls (Chat, report, retest) are not tied to a task, so neither "Delete task conversations" nor the checkbox for deleting a task removes them. As far as the source shows, no way to delete them from the screen or the API was found.

# The task screen: follow the progress

When you come back after stepping away, there are three things you want to know first. Is it still running? How far has it gone? Did it find anything? The task detail is split into ten tabs to answer those three questions.

Press the eye icon (View task details) on a row of the list to enter the detail.

## The header

The strip at the top of the detail holds, from the left, the arrow back to the list, the task's name, its number, the LLM setting, its status, the archive button, and "Pause". For a stopped task, "Pause" becomes "Resume". For a task that ended as `Done` it becomes a gray "Completed", and for a task that ended as `Failed` or `Timed out` it becomes "Ended".

The LLM setting button is for viewing and changing the order of models this task uses. While you have changed nothing, it shows "Follow default configuration" and follows the system-wide active profile (if an agent is bound to a profile, that comes first). If you change the order, it takes effect from the next LLM call.

## The ten tabs

| Tab | What you see |
|---|---|
| Sessions | The agents' conversations, listed in the order "Main agent", "Planner", "System audit", and "Workers". A worker has one session per intent |
| Overview | The description, goals, constraints, scope, asset rules, coverage, token usage, and the current state |
| Exploration path | The exploration graph as one diagram. How to read it is in [Two graphs: the exploration record and the asset map](../how/graphs.md) |
| Broadcast | A list in the order nodes were added to the graph |
| Findings | This task's findings. Findings from the tasks it is linked to appear read-only |
| Retests | Start a retest of a finding and see the conclusions so far |
| Test assets | The list of assets tied to this task. You can add to it with "Add test asset" |
| Asset coverage graph | A diagram that colors the assets in the scope in three ways: examined, not yet examined, and outside the scope |
| Intercept approval | The tool requests waiting for an approval decision, and the record of those on which a decision was made |
| Report | A report summarizing this task's findings and the number of assets by kind (totals over all tasks). It appears with Korean headings ([Findings: read the findings and the report](../basics/read-results.md)) |

### Overview

The "Overview" is one tall screen. From the top, it holds "Task description and goals", "Goal management", "Action constraints", "Task-level asset intercept / allow", "Asset test coverage", "LLM token usage", "Test scope", and "Heartbeat".

You can add, edit, and delete goals, constraints, and asset rules here. Scope entries can only be added or deleted. When you add or edit a goal, the planner is notified and the task resumes. When you delete one, the planner is notified, but the task does not resume. A change to constraints takes effect from the next planning round.

The "LLM token usage" section shows, per model, the number of calls, the input, the output, the cache reads, and the hit rate. The "Heartbeat" section shows the engine's state (`Idle` if it is not running), the number of workers running, the time of the last activity, and the number of goals that were met. If the task has finished, the time it finished is added.

### Broadcast

Nodes added to the graph appear, newest first.

![The Broadcast tab. From the bottom, the starting point, goal, intent, hint, fact, and finding appear, and the right end shows the name of what wrote each one](../images/screen-task-broadcast.png)

A row consists of three marks (the node's kind, number, and state) and the body text. The name at the right end indicates what added the node. `system` is ARTEX, `goals` is the agent that splits goals, `planner` is the planner, `work#3` is a worker, and `human` is a person (such as a hint passed through the Main agent). The field at the top searches the body text, the source, and the node number, and the buttons `Goal`, `Intent`, `Fact`, `Finding`, `Hint`, and `Digest` filter by kind.

If you open a row with the arrow at its start, you see the node's number, kind, source, and time, plus the node's upstream (the node it connects to and the line's name) and its JSON content (`payload`). For a fact, the overview, details, evidence, and confidence of the confirmed observation are in it. Where "Exploration path" is a diagram for seeing relationships, "Broadcast" is a list for reading what was added and when.

### The asset tabs

The "Test assets" tab shows the assets tied to this task, divided by kind into tabs (Root domain, IP, Subdomain, App, Service, Endpoint). In the search field you can write expressions such as `domain=example AND status_code>=400`. The "Source" column shows how the asset was tied to the task. In this example, the `acme-shop` row in the Root domain tab, which opens first, shows "System association", because it was tied automatically. The Service row for the target that ARTEX extracted from the description shows "Task initialization".

![The Asset coverage graph tab. The acme-shop domain and its :8080 service are joined by a line. At the top left are the number in scope, the number examined, and the color legend](../images/screen-task-coverage.png)

The "Asset coverage graph" draws the same assets as a connected diagram. In the legend, green is an examined asset, gray is an asset not yet examined, and a pale circle with a dotted outline is an asset outside the scope. You can drag the circles to move them and scroll to zoom in and out. A gray "⋯" is a folded node, and pressing it expands it.

## Rerun a stopped intent

If an intent stops at `Execution error`, for example because a worker ended after a failed model call, a "Blocked / errored intents" box appears in "Overview". Press "Rerun" in the box, and the intent returns to `Pending` and a worker takes it again. "Rerun all" returns all the stopped ones. The box lists only the first 20, but "Rerun all" returns the rest as well.

Nothing disappears with a rerun. The facts, findings, and assets written back before the stop remain in the graph.

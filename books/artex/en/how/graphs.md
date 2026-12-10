# Two graphs: the exploration record and the asset map

ARTEX keeps the investigation's records in two graphs with different characters. One is the exploration graph of each task, which keeps the course of events: what was thought, what was tried, and what was learned. The other is the asset graph shared across tasks, which keeps the list of the domains, IP addresses, services, and so on that were found.

## The exploration graph

Open the "Exploration path" tab in the task detail, and the exploration graph appears as a single diagram.

![The exploration graph. Start point on the left connects to an Intent in the Done state, Yields lines extend from the Intent to a Fact and a Finding, and a Proves line runs from the Finding to a Goal in the Met state](../images/screen-task-graph.png)

The boxes in the diagram are called nodes. Nodes come in several kinds.

| Kind | Meaning |
|---|---|
| Start point | The task's starting point. It holds the description and goals from when the task was created. The body text starts with the Chinese `任务起点` |
| Goal | What you want to achieve. Its state is one of `In progress`, `Met`, and `Abandoned` |
| Intent | A direction to investigate next. The planner adds intents, and workers take them one at a time. `P5` at the top right is the priority |
| Fact | An observation that a worker confirmed. A result of finding nothing is also kept as a fact |
| Finding | A reported finding. It is handled separately from facts |
| Hint | A clue that a person passed through the Main agent |
| Digest | Old intents and facts folded into one |

An intent's state is one of `Pending`, `Running`, `Done`, `Execution error`, `Budget exhausted`, `Paused`, `Stopped`, and `Deleted`. If a worker ends after a failed model call, the intent becomes `Execution error`.

The lines that connect nodes have four meanings.

| Line | What it connects |
|---|---|
| Spawns | From Start point to a Goal. Goals are born from the task's starting point |
| Intent chain | From any of Start point, Fact, Finding, or Intent to the next Intent. This line shows what the intent was derived from |
| Yields | From an Intent to the Fact and Finding that its worker wrote back |
| Proves | From a Fact or Finding to a Goal. It is the basis for the judgment that the goal is met |

In this example, you read from left to right. One intent is derived from the starting point, the intent produces one fact and one finding, the finding becomes the basis for the goal, and the goal becomes `Met`.

As an investigation gets longer, the graph's nodes multiply. If the planner read everything every time, the text passed to the LLM would get too large, so old intents and facts are folded into a Digest. Folded nodes do not disappear, and you can pull out their contents by number from the Digest's detail.

The "Lineage" tab of a finding's detail shows the connection from that finding back to the starting point in the same form. You can trace back which observations and which directions the finding came from.

## The asset graph

Found assets are recorded not in the exploration graph but in the asset graph. There are seven kinds of asset, Company, Root domain, Subdomain, IP, App, Service, and Endpoint, and you can list them under "Assets" in the sidebar. Workers register assets with the `insert_assets` tool.

The asset graph is shared by all tasks. Assets that another task found appear in the same list too. What is separate for each task is the mark that shows which assets are in the scope of that task's investigation. The basis of this mark is the task's "Test scope", and the proportion examined appears in "Asset test coverage". How to read assets and how to stop registration are explained in [Assets: list what was found](../assets/assets.md) and [Asset blocking: exclude targets you must not touch](../assets/blocking.md).

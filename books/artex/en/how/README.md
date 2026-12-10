# How an investigation proceeds

In this book's lab, a task became `Done` a few seconds after it was created (the model was a stub, which answers without waiting; with a real model, it takes longer because ARTEX waits for the model's responses). In that time, behind the screen, agents with different roles ran in turn: one that splits the goals, one that decides the next direction to investigate, one that actually investigates that direction, and one that turns what was found into a report. The agent that takes a person's instructions runs when a person talks to it.

![Around the exploration graph, the planner adds directions, and workers take them, investigate, and write the results back. Each time a worker finishes, the planner wakes up](../images/agent-loop.svg)

At the center of an investigation is the exploration graph that each task has. The planner reads the graph and adds directions (intents) that have not been investigated yet. A worker takes one intent, investigates it with tools, and writes the facts and findings it learned back to the graph. Each time a worker finishes, the planner wakes up and reads the graph again. When it judges that evidence satisfying the goals has been found, the planner sets the task to `Done` and stops the running workers.

This flow is visible as it is in the task detail on the screen. "Sessions" lists the conversations by role, and "Exploration path" draws the graph. The two pages in Part 2 explain the mechanisms behind them.

- [Agents: LLMs split by role](agents.md): what each role is responsible for and which tools it uses.
- [Two graphs: the exploration record and the asset map](graphs.md): what shape the investigation's records take.

The log lines you saw in [Tasks: run your first investigation](../basics/first-task.md) correspond to the flow explained here.

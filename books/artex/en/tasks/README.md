# Tasks

The unit of investigation in ARTEX is the task. A task bundles the description of the target, the goals you want to achieve, the range you may investigate (the scope), the actions you must not take (the constraints), the records so far, and the agents that are running.

Open "Tasks" in the sidebar, and the list of tasks appears.

![The list of tasks. Four states, Queued, Running, Paused, and Done, appear, and the right end has the actions for details, pause and resume, pin, archive, and delete](../images/screen-task-list.png)

The "Current tasks" tab lists the tasks that are running and the ones that have finished. Tasks you have cleared away move to the "Archived" tab. Above the table are search fields for description, goal, and number, filters for status and category, and the buttons "Concurrency settings", "Manage categories", and "New task".

The table's columns are as follows, from the left. If the screen is too narrow, the columns on the right are cut off or hidden.

| Column | Meaning |
|---|---|
| ID | The task number. Used in the API and when specifying links on the screen |
| Name | The name. You can change it with the pencil. The star marks the task that ARTEX treats as the "active" one. A newly created task becomes active, and the star does not follow the task you open on the screen. It is separate from the pin mark, and pinned tasks gather at the top of the list |
| Description, Goal | The beginning of the description and goal that you entered when creating the task |
| Status | One of `Created`, `Queued`, `Running`, `Paused`, `Done`, `Failed`, and `Timed out` |
| Goal progress | The number of goals that were met, and the total number of goals. If it is `1/1`, all are met |
| Findings | The number of findings, in order of severity as `Critical/High/Medium/Low`. If it is `0/0/0/1`, there is one `Low` finding |
| Running workers | The number of workers running now |
| Created, Duration | The time it was created, and the time it has run |
| Token | The tokens used. `In` is input, `Ca` is cache, and `Out` is output |
| Actions | Open the detail (the eye), pause and resume, pin, archive, delete |

This chapter explains the life of a task in four parts.

1. [Creating a task: goals, scope, constraints](create.md): the input fields when you create one, and what you can change afterward.
2. [The task screen: follow the progress](detail.md): how to read the ten tabs in the task detail.
3. [Chat: instruct a running task](chat.md): how a person talks to the Main agent and changes direction.
4. [Pause, resume, delete, and archive](control.md): stopping, continuing, and clearing away.

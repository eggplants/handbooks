# Pause, resume, delete, and archive

Partway through a task you have started, you begin to worry about model usage charges. Or the investigation is over and you want to tidy the list. A task's life has four ways of handling it: continue it, stop it, put it away, or throw it away. How much each can be undone differs.

## Pause and resume

You can stop a running task with the pause button on its row in the list, or with "Pause" in the header of the detail. If you select several rows in the list, "Pause N" and "Resume N" appear at the top, and you can act on them together.

When you stop a task, its status becomes `Paused`. The workers that were running have their running tools interrupted. "tool execution interrupted" stays in the worker's conversation, and the intent goes back to `Pending`. If the Main agent is in the middle of an answer, that one answer stops too. Chat, however, is still accepted after the stop.

When you resume, workers take the intents again. The log shows a line for the stop and a line for the resume.

```console
$ docker logs artex 2>&1 | grep -E '#9 |task 9 ' | grep -E 'paused|resumed|领取意图'
2026/12/09 21:22:25 [worker work#2] task 9 领取意图 #68
2026/12/09 21:22:39 [task] #9 paused
2026/12/09 21:24:07 [task] #9 resumed
2026/12/09 21:24:08 [worker work#2] task 9 领取意图 #68
```

A resumed worker continues from where its interrupted conversation left off. All the model sees is "tool execution interrupted", and the output of the interrupted command does not come back. If you stop a long-running scan, whether to run the same command again after resuming is up to the model.

A task that ended as `Done`, `Failed`, or `Timed out` cannot be stopped. The button in the list turns gray, and the API returns "A terminated task cannot be paused". If you send the stop operation again to a task that is already paused, "The task is already paused" is returned.

## Limit how many tasks run at once

With "Concurrency settings" in the list, you can put an upper limit on the number of tasks that run at the same time.

![The Task concurrency limit dialog. It has a switch and a field for the upper limit](../images/screen-task-concurrency.png)

The limit is off by default. When you turn it on, the default limit is 5. Tasks created after the limit is reached become `Queued`, line up in the order they were created, and start automatically whenever a slot opens. With the limit set to 1 and three slow tasks created, the first became `Running` and the other two became `Queued`. Two seconds after the first one finished, planning of the next task began. A paused task also gives up its slot.

## Bound a task by time

If you enter minutes in "Task timeout" in "New task", the time elapsed since the task first ran gets an upper limit. Time spent paused counts too. When the time comes, the task does not stop at once. First, the agents that are running record the results so far. Next, the planner, without adding new intents, judges once, as a last step, whether the goals are met. If the goals are met, the task ends as `Done`, and if not, as `Timed out`.

## Archive

When you want to take a finished task off the list while keeping the chance to look back at it later, archive it. Archiving compresses the task's graph, its related records, the assets and traffic that belong only to that task, its working files, and its LLM records into a local storage location.

Only a paused task or a finished task can be archived. For `Running` and `Queued` tasks, the archive button in the list is gray. When another task directly takes over this task (linked with "Linked tasks"), archive that other task first.

An archived task disappears from "Current tasks" and moves to the "Archived" tab.

![The Archived tab. In the row for acme-shop-baseline, the original status (Done), the compressed size (20.3 KB, 75% reduction), and the processing state (Restorable) are shown, and the right end has the restore and delete buttons](../images/screen-task-archived.png)

The storage location is `data/archives/tasks/`. The task in this example (number 5) shrank from 83,432 bytes to 20,753 bytes and was placed under the name `task-5-2.tar.zst` (the task number and the archive number). The state advanced through `Archive queued`, `Archiving`, and `Restorable`, and it finished in a few seconds.

If you press the restore button on a "Restorable" row, the task returns to the original list. The restored task kept the status `Done`, its goals were met 1/1, and its findings were still there. When the restore finishes, the compressed file and the "Archived" row disappear.

The trash button deletes the archive itself, in a way that cannot be undone.

## Delete

Use the trash button in the list to delete a task.

![The Delete task dialog. Below the explanation that the history and exploration graph will be deleted, there are six checkboxes for choosing whether to delete related data too](../images/screen-task-delete.png)

If you delete without choosing anything, only the task's execution history and exploration graph are deleted. For the next five, only what you choose is deleted. By default, all are unchecked.

| What you choose | What is deleted |
|---|---|
| Associated assets | The assets that belong only to this task. For assets shared with other tasks, only the link to this task is removed |
| Associated traffic | The traffic records that exactly match the host names of the related assets. The traffic of shared hosts that other tasks refer to is kept |
| Task files | The uploaded files, command output, and other artifacts in the working directory |
| Associated findings | The findings that this task created, and the report for each finding |
| LLM request/response records | The details of the LLM requests, responses, tokens, and errors recorded in this task |

"Delete all" selects all five together. The token usage ledger (`llm_usage`) is not deleted whichever items you choose (according to a comment in the source).

If you delete without choosing findings, the findings remain in the Findings list as findings that belong to no task. The response from the API when all five items were chosen was as follows.

```json
{"deleted":"7","assets_deleted":0,"assets_detached":2,"traffic_deleted":0,"files_deleted":true,"findings_deleted":1,"llm_records_deleted":0}
```

The assets were shared, so they were not deleted. Instead, 2 links were removed (`assets_detached`). The traffic and LLM records are 0 because recording was off in this environment. The settings that keep traffic records and LLM records are in [System settings: global defaults](../system/settings.md).

A deletion cannot be undone. For tasks you want to keep, archive them instead of deleting them.

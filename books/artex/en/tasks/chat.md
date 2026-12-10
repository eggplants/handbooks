# Chat: instruct a running task

A few minutes after you start a task, you are watching the log, and it begins to look as if the planner is heading in the wrong direction. You want a different port checked first. You want this direction dropped. When that happens, the agent a person talks to is the Main agent.

The Main agent does not push the exploration forward itself. It turns a person's words into hints that the planner can read and intents that workers can take, and writes them to the graph.

## Talk to it

Open the "Sessions" tab in the task detail and choose the session under "Main agent". Write in the field at the bottom and send.

![The Sessions tab. In the Main agent's session, the add_hint tool was called on a person's sentence, and a reply follows](../images/screen-task-main-agent.png)

The field shows the faint text "Message the main agent; use @ to cite findings, assets, and more…". If you type `@`, you can choose a finding or an asset and cite it in your sentence. If you attach a file with the paperclip icon, the file is placed in `uploads/` in the task's working directory, and the Main agent receives its absolute path.

The sentence you send is accepted immediately (HTTP 202), and the reply streams into the session as the agent thinks. The tools that the Main agent called are lined up with their inputs too. In this example, `add_hint` was called, and the person's sentence became a hint.

While the Main agent is answering in the same task, you cannot send the next sentence. The field shows "The main agent is running. You can ask with /btw…", and the send button turns into the stop button "Stop the current run". Only the one answer in progress stops, and the planner and workers keep running.

The stub behind this screen turns any sentence into a hint as it is and gives a fixed reply. A real model reads the meaning of the sentence and chooses one of the following five.

| What the person wants to say | What the Main agent does |
|---|---|
| Change direction, or put the emphasis on this kind of problem | Writes a hint for the planner with `add_hint`. The planner reads it the next time it plans |
| Investigate this target now | Adds an intent of priority 8 to 10 with `add_intent`. For a task that finished with all goals met, the system starts it running again, and when that intent finishes, the task returns to its original finished state (a task that finished with goals still open goes back into a planning round when it is started again; according to the source) |
| Correct how a running worker proceeds | Adds an instruction to the running intent with `steer_work`. It does not stop the worker, and takes effect before its next action |
| Add a goal to achieve | Adds goals with `set_goals`. A task that has finished or stopped starts moving, and the planner judges anew whether the added goals are met |
| Add what is allowed and what is not | Adds constraints with `set_constraints`. They reach the planner and workers from the next planning round |

You can also ask about the progress. The Main agent has tools to read the overview of the graph, the findings, the facts, the assets, and the workers' output.

## What happened

The hint remains in the graph as a node.

![The Broadcast tab. A Hint whose source is human, in the Pending adoption state, sits between an intent and a fact](../images/screen-task-broadcast.png)

`#98`, the `Hint` node, has the source `human` and the state `Pending adoption` (waiting to be adopted). When a hint is added, the planner wakes up. In the server log, a planner line appeared right after the hint was sent.

```console
$ docker logs artex 2>&1 | grep 'task 15'
2026/12/09 21:29:24 [seed] task 15: 目标站点 http://acme-shop:8080
2026/12/09 21:29:25 [planner] task 15 规划中…(edge 触发)
2026/12/09 21:29:25 [planner] task 15 规划完成
2026/12/09 21:29:26 [worker work#3] task 15 领取意图 #97
2026/12/09 21:29:31 [planner] task 15 规划中…(edge 触发)
2026/12/09 21:29:31 [planner] task 15 规划完成
2026/12/09 21:30:06 [worker work#3] task 15 意图 #97 结束: done (写回 事实1 资产0 漏洞1)
2026/12/09 21:30:07 [planner] task 15 规划中…(edge 触发)
2026/12/09 21:30:07 [planner] task 15 判定目标达成: 所有 1 个目标均已 met（最后由 goal 96 触发）
```

The `规划中…(edge 触发)` on the fifth line of the output is the planning that the hint triggered. In this run, the worker was made to wait 40 seconds before `curl`, and the hint was sent during that time. Even after the planning finished, the running worker did not stop, and it finished its own intent to the end. It is the planner that reads the hint, and the hint takes effect from the intents that the planner adds next. To change the direction of a worker that is running now, ask the Main agent for `steer_work`.

## What to know

The Main agent is also given tools to read and write files, search, run a shell (`Bash`), and fetch the web. Its prompt asks it not to explore by itself but to turn requests into hints and intents, but there is no guarantee that the model obeys. The mechanism that stops a tool run and checks it is explained in [Intercept rules: stop a tool run and check it](../safety/intercept-rules.md).

Pause interrupts the single answer that the Main agent is giving at that moment. Even while the task is paused, however, chat is accepted.

Press "New" at the right of "Main agent" to start a new session, which does not carry over the earlier conversation. Use it when the conversation has grown long and its thread has become scattered.

The "Side question" next to the session name is a window for asking an independent question based on the context that the Main agent currently holds. No tools are used, and the task keeps running. You can use it after the Main agent has run once.

When no LLM is set, the Main agent falls back to answering by rules alone. A sentence that begins with `intent ...` becomes an intent, a sentence that begins with `hint ...` becomes a hint, and any other sentence gets back the number of assets, waiting intents, and confirmed findings.

The "Chat" in the sidebar is a separate place. There you talk with conversational agents such as Auto, apart from tasks. The conversations of the reporter that runs for each finding also appear here, under titles such as `工具触发 · report_finding · task#15`. Agents are described in [Agents: tune prompts and tools](../extend/agents.md).

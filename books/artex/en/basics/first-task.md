# Tasks: run your first investigation

Write one sentence describing the target and one stating what you want to achieve. That is all you give ARTEX at the start. Here, you have it read the top page of `acme-shop`, a small web server that you set up yourself, just once.

## Create a task

Open "Tasks" in the sidebar and press "New task".

![The New task sheet. Name holds acme-shop-headers, and Description and Goal hold the target and what you want to achieve](../images/screen-task-new.png)

Only two fields are required: "Description" and "Goal". If either is empty, "Enter a description and goal" appears and the task cannot be created.

- Description: the target and its background. The example shown faintly in the field is `Test the site example.com`.
- Goal: what you want to achieve. The example in the field is `Gain admin page access, gain server access`.

This book's example used the following text. The description says up front that the target is only the `acme-shop` container and that nothing else is touched.

```text
Description: Authorized lab test of the fictional Acme Shop at http://acme-shop:8080/ (our own container, no other target)
Goal: Record what the top page of http://acme-shop:8080/ reveals in its response headers
```

Name is a label for telling tasks apart later, and you can leave it out. The other fields (category, file upload, carrying over a previous task, per-task asset rules, the order of LLM fallbacks, a timeout, and so on) are explained in [Creating a task: goals, scope, constraints](../tasks/create.md).

Press "Create", and the task is created and appears in the list. Right after that, ARTEX does two things.

1. It extracts the target from the text of the description and the goal and registers it as an asset. It uses the first URL it finds, or an IP address if there is no URL, or a domain if there is no IP address. If it finds none, the log gets a line saying that it could not read a host or IP address for the target and that you should set the scope by hand.
2. It splits the Goal you entered into the investigation's goals (shown as Goal on the screen). The LLM decides how to split it. If the LLM cannot split it, the Goal text you entered becomes a single goal as it is.

## Watch it work

The "Status" in the task list is one of `Created`, `Queued`, `Running`, `Paused`, `Done`, `Failed`, and `Timed out`. Open a row in the list to go to the task's detail.

The "Sessions" tab lists, by role, the conversations of the agents that ran in the task. The "Main agent" is the one a person talks to, the "Planner" decides the next direction to investigate, and the "Workers" actually investigate that direction. "System audit" keeps system events such as LLM switching.

![The Sessions tab of the task detail. A worker session is open, and it shows that the worker ran curl with Bash and called record_fact and report_finding](../images/screen-task-worker.png)

Open the worker's session and you can see the commands it ran. In this example the worker ran `curl -si --max-time 10 http://acme-shop:8080/ | head -n 8` once, and wrote the `Server` header that came back into `record_fact` (recording a confirmed observation) and `report_finding` (reporting a finding). `Input 400` and `Output 40` at the top right are the tokens this session used.

The server log also shows the progress. The lines about the task's progress are in Chinese.

```console
$ docker logs artex 2>&1 | grep 'task 8'
2026/12/09 21:08:46 [task] 新建任务 #8 «Authorized lab test of the fictional Acme Shop at http://acme-shop:8080/ (our own container, no other target)» 目标: Record what the top page of http://acme-shop:8080/ reveals in its response head
2026/12/09 21:08:46 [seed] task 8: 目标站点 http://acme-shop:8080
2026/12/09 21:08:47 [planner] task 8 规划中…(edge 触发)
2026/12/09 21:08:47 [planner] task 8 规划完成
2026/12/09 21:08:48 [worker work#2] task 8 领取意图 #63
2026/12/09 21:08:48 [worker work#2] task 8 意图 #63 结束: done (写回 事实1 资产0 漏洞1)
2026/12/09 21:08:49 [planner] task 8 规划中…(edge 触发)
2026/12/09 21:08:49 [planner] task 8 判定目标达成: 所有 1 个目标均已 met（最后由 goal 62 触发）
```

Here is how to read it. `新建任务` means the task was created. `目标站点` means the target was extracted from the description and made an asset. `规划中` and `规划完成` mean the planner thought about the next direction and decided it. `领取意图` means a worker received one direction (an intent). `意图 … 结束: done` means that worker finished (what follows `写回` says it recorded 1 fact, 0 assets, and 1 finding). The last line, `判定目标达成`, means the planner judged that all the goals were met.

When all the goals are judged to be met, the task becomes `Done`. The stub answers without waiting, so all of this finished in a few seconds. With a real model, it takes longer because of the wait for the model's responses.

## Stop it partway

You can stop a running task from the actions on its row in the list, or with "Pause" in the header of the detail. After you stop it, "Resume" in the same place continues it. How to stop a task and the state it is in afterwards are explained in [Pause, resume, delete, and archive](../tasks/control.md).

Next, read the findings that were found. Go on to [Findings: read the findings and the report](read-results.md).

# Findings: organize the findings

Once you have more than 10 findings, just deciding the order to read them in takes effort. You want to see the high-severity ones first. You want to see only one task's findings. You have been told that something was fixed and want to check again. The "Findings" screen has operations for these needs in three layers: the list, a single row, and the detail page. The basic way of reading was explained in [Findings: read the findings and the report](../basics/read-results.md).

## Narrow and group the list

Above the table are the filter controls.

| Control | What it does |
|---|---|
| Search field (Search vulnerability content) | Searches the content of findings |
| `All`, `Critical`, `High`, `Medium`, `Low` | Filters by severity |
| Status, type (Vulnerability type), task | Each filters with its own dropdown. The task option "Unlinked / deleted task" shows only the findings that no longer have an original task |
| `By severity`, `By time` | Chooses the sort order, by severity or by time |

Findings that have no original task are left over when you delete a task without ticking the option to delete its findings along with it ([Pause, resume, delete, and archive](../tasks/control.md)).

The three buttons at the top right switch how the table is shown.

- `All vulnerabilities`: all findings are lined up in one table.
- `By task`: findings are grouped into one row per task. A row shows the task's name and number, its description, its status, the count per severity, and the time of the last finding. If you open a row with the arrow on the left, you get the table of that task's findings.
- `By asset`: a tree of assets appears on the left. If you choose a branch, the table narrows to the findings tied to that asset.

![The By task view. One row per task is listed, and the first row is open, showing that task's table of findings](../images/screen-findings-by-task.png)

The asset tree has the levels `Company`, `Root domain`, `Subdomain`, `IP`, `App`, `Service`, and `Endpoint`. Findings that are tied to no asset are grouped in the `Unlinked` branch. None of the findings in this test environment is tied to an asset, so the tree shows just one branch, `未关联资产`. In this version, the name of that branch is fixed in Chinese.

You can select rows with the checkbox at the left end of the table. When you select, `N selected` appears to the left of "Export" at the top right.

## Open a row

If you press the arrow to the left of a row, that row opens in place.

![An opened row. It has fields for fixing the name, type, and severity with a Save button, then the evidence and the detailed report](../images/screen-finding-expanded.png)

The upper part has fields to correct the finding's name, type (Type), and severity. After you correct them and press "Save", "Saved" appears. If you empty the name, the type takes its place.

Below it are the evidence (Evidence) and the detailed report (Detailed report). "Copy" at the right of the report copies the body to the clipboard as Markdown. The agent that writes the detailed report and the structure of its body are explained in [Reports: a report per finding](reports.md).

You change the status with the "Status" dropdown on the row. When you choose one, a notification such as "Marked as "Fixed"" appears. How to use the nine statuses is in [Findings: read the findings and the report](../basics/read-results.md).

## `Retest`: check again whether it was fixed

When you are asked to check something that has been fixed, rereading the finding's evidence yourself and writing "it seems fixed" is risky. If an LLM wrote the finding in the first place, you want a different LLM to do the checking, in an independent conversation. That is `Retest`.

Press "Retest" on a row, or "Start retest" on the detail page, and a dialog opens.

![The Finding retest dialog. It has an explanation, an Additional notes field, and Cancel and Start retest buttons](../images/screen-finding-retest-dialog.png)

The retest agent (`retester`) reads the original evidence, the original task's constraints, and the note you write here, and in an independent conversation checks only the original problem. In the notes field (Additional notes) you can write conditions such as the number of the fixed version or the account to use. The limit is 4000 characters. The default prompt forbids starting a scan of everything, creating a new task, and registering the finding again as a duplicate.

The conclusion is one of the following three.

| Conclusion | Meaning |
|---|---|
| `Reproduced` | The original problem reproduced again |
| `Fixed` | It no longer happens under the original conditions, and the control for comparison works. The evidence supports this |
| `Inconclusive` | It cannot be confirmed. For example, there is no login state, the target cannot be reached, or the evidence is insufficient |

The default prompt instructs the agent not to conclude `Fixed` from a single failure. Only when the conclusion is `Fixed` and the conversation ended normally does the finding's status change to `Fixed` automatically. With any other conclusion, the status does not change.

While a retest is running, "Retest" on the row changes into a spinning "Retesting", and pressing it opens that conversation on the Chat screen. If you try to start another retest on a finding that already has one running, "This finding is already being retested. Check the existing session" appears. Findings from linked tasks that appear in a task's Findings tab are read-only, so "Retest" does not appear for them.

The "Finding retest" section of the detail page keeps the earlier retests, newest first.

![A finding's detail. In the Finding retest section, two histories, Fixed and Reproduced, are listed, and the Status on the right is Fixed](../images/screen-finding-retest.png)

In this example, two retests were run on the same finding. The first had no note, and the second had the note "The fix v2 is deployed. Verify the original request again." Each history item has a one-sentence conclusion, the note, the "Retest evidence" (the steps and observations in Markdown), and "View session", which opens the conversation.

The conclusions on this screen were returned by the stub's script. The script returns `Fixed` if the note contains `fix v2`, and `Reproduced` if it does not. In both runs, the target's `Server` header did not change. The example only shows how the status changes on `Fixed`. It is not the result of a real model examining the target again.

You can also start a retest of a task's findings from the "Retests" tab of the task detail.

## `Deep-dive`: dig into a problem that was found

A problem found at a low severity might be the entrance to a more serious one. If you create a new task when you think so, it is separated from the original task's records. `Deep-dive` adds an instruction to dig deeper to the original task.

Press "Deep-dive" on a row, and a dialog opens.

![The Deep-dive on vulnerability dialog. It explains that a worker intent of priority 10 is created in the original task, and has an Attack description field](../images/screen-finding-deepdive-dialog.png)

The field is named `Attack description`. Write the route you want to check, the boundary conditions, the goal, and the evidence you expect, in up to 4000 characters. Press "Create deep-dive intent", and a worker intent of priority 10 is added to the original task. The intent takes over the asset links of the finding.

Even if the original task is `Done`, an intent can be added. The task is started again, and when the intent finishes, it returns to `Done`.

```console
$ docker logs artex 2>&1 | grep 'task 16' | tail -2
2026/12/09 21:46:53 [worker work#2] task 16 领取意图 #106
2026/12/09 21:46:53 [worker work#2] task 16 意图 #106 结束: done (写回 事实1 资产0 漏洞1)
```

`#106` is the intent created by "Deep-dive". If you read the intent's record through the API, the priority is `10`, the creator (`origin`) is `human`, and the body contains the number of the original finding (`source_finding_id`).

The stub's script did not read the description that was entered. It ran `curl` against the top page once more and registered the same finding as a new one. A real model would investigate the route written in the description.

For a finding whose original task no longer exists, "Deep-dive" does not appear.

## The detail page and lineage

Press a finding's name, and its detail page opens. The "Overview" at the top holds, from the top, the summary, retests, evidence, linked traffic, and the detailed report, and the card on the right shows the number, severity, status, type, asset, task, and time of discovery. The linked traffic is explained in [Traffic: record traffic as evidence](traffic.md).

The "Lineage" tab shows, as a graph, which intent the finding was born from.

![The Lineage tab. Start point connects to Intent with an Intent chain line, and Intent connects to Finding with a Yields line](../images/screen-finding-lineage.png)

From the left, the task's starting point (`Start point`), the intent (`Intent`; `P5` means priority 5, and `Done` means it finished), and the finding (`Finding`) are joined by lines. The line `Intent chain` shows what the intent was derived from, and `Yields` shows what the intent produced. The card of the starting point begins with the Chinese prefix `任务起点`. How to read the graph is in [Two graphs: the exploration record and the asset map](../how/graphs.md).

When you want to check which line of investigation a finding came from, look here first. If the intent was examining a place unrelated to the target, the finding's basis is thin.

## Export

When you hand findings to another tool or a report, export them. Press "Export" at the top right of the table.

![The Export vulnerabilities dialog. The scope can be the current filter results, all, or the selected ones. The format can be one combined Markdown file, split Markdown files, CSV, or JSON](../images/screen-findings-export.png)

You choose the scope from three.

- "Export current filter results": the result of the filter shown on the screen.
- "Export all": all findings, regardless of the filter.
- "Export N selected": the rows you selected in the table.

You choose the format from four.

| Format | Contents |
|---|---|
| Markdown combined report | One `.md`. The count totals, and for each finding the summary, evidence, and detailed report |
| Markdown split files | A `.zip` containing one `.md` per finding. For a finding with linked traffic, the raw data of that traffic also goes under `evidence/` |
| CSV table | One `.csv`. UTF-8, with a BOM at the start |
| JSON | One `.json`. An array of findings |

The file name contains the time of export, as in `findings-20261209-215052.zip`. The headings of the Markdown and CSV are fixed in Korean. They do not change even if you change the screen language. The meaning of the headings is in [Reports: a report per finding](reports.md).

You can also export through the API, without using the screen. How to attach authentication is in [Create a task from the API with `curl` and `jq`](../recipes/api-task.md).

```console
$ curl -s -H "Authorization: Bearer $TOKEN" \
    'http://127.0.0.1:8787/api/exploration/findings/export?scope=selected&ids=5&format=csv' \
    | tail -c +4 | head -n 1
ID,이름,유형,심각도,상태,소속 작업,발견 시각,개요,트래픽 증거 개수,트래픽 증거 ID
```

`tail -c +4` skips the BOM (3 bytes) at the start. `scope` is one of `selected` (list finding numbers in `ids`, separated by commas), `filtered`, and `all`, and `format` is one of `md-single`, `md-zip`, `csv`, and `json`. With `scope=filtered`, you can pass `severity`, `status`, `vulnclass`, `task_id`, `q` (search), `sort`, and `asset_scope`, which mean the same as the filters on the screen.

The JSON in this example has 16 fields. Some fields, such as `traffic_bindings` and `assets`, are added only when they have a value.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" \
    'http://127.0.0.1:8787/api/exploration/findings/export?scope=selected&ids=5&format=json' \
    | jq -c '.[0] | keys'
["evidence","evidence_version","finding_id","id","name","report","report_evidence_version","report_stale","severity","status","summary","task_description","task_id","traffic_count","ts","vulnclass"]
```

`status` and `severity` come out as internal values (`confirmed`, `low`), not the screen's display (`Confirmed`, `Low`). `report` is the detailed report, and `report_stale` is a mark that says the traffic evidence changed, so the report needs to be rewritten.

## Delete

You can delete a finding with the trash icon at the right end of its row. The confirmation dialog says "This permanently deletes the item. It is also removed from the vulnerability list, the task's vulnerability tab, and the exploration graph. This action cannot be undone." The finding disappears from the list, the task's Findings tab, and the exploration graph, and it cannot be restored. If the screen is too narrow, the icon at the right end is cut off. Export before you delete.

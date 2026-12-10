# Findings: read the findings and the report

The task became `Done`. What you check next is whether what is said to have been found was really found. The LLM wrote the findings, and an LLM can write even weakly supported claims in convincing prose. Before you trust a finding's name or description, read the evidence field.

## The list of findings

Open "Findings" in the sidebar, and the findings of all tasks gather in one table. The page heading is "Vulnerabilities".

![The list of findings. Tiles with counts are at the top, the filter fields in the middle, and the table below. The finding in the first row is Low and its status is Confirmed](../images/screen-findings.png)

The tiles at the top show the total number of findings, the number with the status `Pending`, and the numbers with the severity `Critical`, `High`, `Medium`, and `Low`. You can filter the table by a text search, severity buttons, status, type, and task, and you can sort by severity or by time. "All vulnerabilities", "By task", and "By asset" at the top right switch how the table is shown: as one list, per task, or per asset.

## Read one finding

Press a name in the table, and the finding's detail opens.

![The detail of a finding. Summary, Finding retest, and Evidence / PoC are on the left, and the Status card on the right shows severity, status, type, task, and the time of discovery](../images/screen-finding-detail.png)

Read "Evidence / PoC" first. It shows, as they are, the command output and the responses that the worker recorded. In this example, it holds the beginning of the response that `curl` received, including the line `Server: BaseHTTP/0.6 Python/3.12.16`. That one line confirms the claim in "Summary" that the Server header announces the implementation and version. Do not trust a finding whose evidence field is empty or does not match its claim.

The "Linked traffic" section below it lists the traffic records tied to the finding. In this example there are none, and the evidence is only the string that the worker pasted. How to tie traffic records to a finding is explained in [Traffic: record traffic as evidence](../results/traffic.md).

## Decide the status

A finding's status is for people to sort findings, and the findings that the agents create start at `Pending`. Choose from nine statuses in the "Status" column of the table or in the card on the right of the detail.

![The Status dropdown. Nine options appear: Pending, In progress, Confirmed, Resolved, Fixed, False positive, Ignored, Duplicate, and Risk accepted](../images/screen-findings-status.png)

| Status | When to use it |
|---|---|
| Pending | A new finding. Nobody has looked at it yet |
| In progress | Being handled |
| Confirmed | Checked and judged to be real. Not fixed yet |
| Resolved | Handling is complete |
| Fixed | Fixed |
| False positive | It was a false alarm |
| Ignored | You decided not to act on it |
| Duplicate | The same as another finding |
| Risk accepted | You accept the risk and leave it as it is |

You can change the severity too, with the dropdown in the detail card. Change it when you think the severity that the LLM assigned does not match the evidence.

## The task's report

The "Report" tab of the task detail shows a Markdown report that summarizes the findings found in the task and the number of assets per kind. The asset counts are not limited to the task; they are totals over all tasks.

![The Report tab of a task. The headings and item names are in Korean Markdown, and the report gathers the finding's name, overview, and PoC](../images/screen-task-report.png)

The headings and item names of this report are in Korean. They do not change even if you set the screen to English or set `ARTEX_LANG`. `침투 테스트 보고서` means a penetration test report, `요약` means summary, `취약점` means vulnerability, and `증거` means evidence. The content of a finding (its name, overview, and evidence) appears in the language the agent wrote it in. The list of headings and how to export the report are in [Reports: a report per finding](../results/reports.md).

# Reports: a report per finding

Someone who is handed only a finding's name and summary and a few lines of evidence asks next: How far does the impact reach? How can I reproduce it? What do I have to do to fix it? Every time a finding is registered, ARTEX runs another agent that writes a report for that finding alone. It is separate from the report for the whole task.

## The agent that writes the report

The agent that writes the report for each finding (the "Detailed report" on the screen) is called `reporter`. Its name on the screen is the Korean "보고서 작성", and on the Agents page it carries the "Custom" mark ([Agents: LLMs split by role](../how/agents.md)). Whenever a worker registers a finding by calling `report_finding`, a trigger fires and one conversation starts per finding. By default, up to 5 conversations run at the same time. The conversations appear in "Chat" in the sidebar, under titles like the following.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/conversations \
    | jq -r '.conversations[:4][] | [.id, .agent_key, .title] | @tsv'
16	reporter	工具触发 · report_finding · task#17
15	reporter	工具触发 · report_finding · task#16
14	retester	复测 #12 · Server header discloses the implementation and its version
13	retester	复测 #12 · Server header discloses the implementation and its version
```

In the titles, `工具触发` means it was started by a tool call, and `复测` is the Chinese word for retest.

Following its default prompt, the agent works in this order.

1. It reads the finding's full evidence with `get_task_node_detail`. The evidence attached to the trigger can be truncated.
2. It reads the list of traffic tied to the finding, and its version (`version`), with `get_finding_traffic`. Even if the list is empty, it writes the report.
3. It reads the worker's execution records with `list_task_worker_traces` and `get_task_worker_trace`, and rereads how the finding was found and how it was confirmed.
4. It writes the report in Markdown and saves it to the finding with `update_finding_report`. It passes the version it read as `evidence_version`.

The structure that the default prompt asks for is: summary, impact and harm, scope of impact, reproduction steps, evidence, PoC, root cause, and fix proposal. Of these, the evidence, reproduction steps, and fix proposal are indispensable. The prompt also includes, as discipline, not to write anything that the evidence does not support, and to mark anything not yet checked as unverified.

The default prompt ends with `全程中文` (all in Chinese). The language of the detailed report, however, follows the output language in System settings (`output_language`; the default is `en`): ARTEX appends to the end of the prompt a language instruction that the prompt body cannot override (according to a comment in the source). Where it conflicts with `全程中文`, the appended instruction takes priority by the source's design. Which of the two a real model follows was not checked in this book. `output_language` has no Japanese among its values, so this book found no reliable way to receive the report in Japanese ([System settings: global defaults](../system/settings.md)). In this book's examples, the stub's script wrote the reports, so the language of the reports was not verified.

This agent is created only once, at first startup, and you can rewrite or delete it on the screen. After you delete it, it is not created again (according to the source). If you delete it, detailed reports are no longer written. The number of LLM conversations grows with the number of findings, so model usage charges grow too.

## Where the report appears

The detailed report appears in the following places.

- The "Detailed report" in the row that you open in the list. "Copy" on the right copies it as Markdown.
- The "Detailed report" on a finding's detail page.
- The Markdown combined and split exports of findings (the heading is "상세 보고서"), and `report` in the JSON.

There are places where it does not appear. The CSV export of findings contains only up to the summary. The task's "Report" tab does not include the detailed reports either. How to export is in [Findings: organize the findings](findings.md).

![The Detailed report on a finding's detail page. At the top, a notice says that the traffic evidence changed and the report needs to be rewritten](../images/screen-finding-report-stale.png)

The report on this screen was written by the stub's script, so it differs from the structure that the default prompt asks for.

## When the traffic evidence changes

A report is tied to the version of the traffic evidence at the time it was written. If you tie traffic to the finding later, the evidence version goes up and no longer matches the version the report was written at. At the top of the "Detailed report" on the detail page, "Traffic evidence changed, so the detailed report needs to be regenerated." appears. The image above shows that state.

This version of the screen has no dedicated button to ask for a rewrite. The findings that need a rewrite are those whose `report_stale` is `true` in the JSON export. The following command builds the list.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" \
    'http://127.0.0.1:8787/api/exploration/findings/export?scope=all&format=json' \
    | jq -r '.[] | select(.report_stale) | [.finding_id, .name] | @tsv'
12	Server header discloses the implementation and its version
```

## The task's report

The "Report" tab of the task detail shows "Penetration Test Report (Markdown)". It is separate from the per-finding reports, and it summarizes that task's findings and the counts of all assets registered in ARTEX. It is built from the records at that moment each time you open it, and the generation time changes each time too. With the API, `GET /api/report?task=<task number>` returns the same Markdown.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/report?task=16' | head -n 11
# 침투 테스트 보고서: Authorized lab test of the fictional Acme Shop at http://acme-shop:8080/ (our own container, no other target)

- **작업 목표**: Record what the top page of http://acme-shop:8080/ reveals in its response headers
- **생성 시각**: 2026-12-09 21:54:12

## 요약

- 확인된 취약점: **2**건
- 자산: root_domain 1, service 1

## 취약점
```

At the top are the task's description and goal, the time it was created, the number of findings (this task's, up to 1,000), and the number of assets by kind (system-wide, all tasks together). After that, the findings follow one by one, in the order of the severity mark (`[LOW]`), the name, the summary, and the evidence under "PoC / 증거". All of the task's findings are included, regardless of their status.

## What the headings in the exports mean

The headings of the findings export and of the task's report are fixed in Korean. They do not change even if you change the screen language or set `ARTEX_LANG`. Their meanings are as follows.

| Heading or item | Meaning | Where it appears |
|---|---|---|
| 침투 테스트 보고서 | Penetration test report | The task's report |
| 작업 목표 | The task's goal | The task's report |
| 생성 시각 | Time of creation | Both |
| 요약 | Summary | Both |
| 확인된 취약점 | Confirmed vulnerabilities (`N건` means N items) | The task's report |
| 자산 | Assets | The task's report |
| 취약점 | Vulnerabilities | The task's report |
| PoC / 증거 | PoC and evidence | The task's report |
| 취약점 요약 보고서 | Vulnerability summary report | The findings export |
| 취약점 총계 | Total number of vulnerabilities | The findings export |
| 심각도, 개수 | Severity, count. The rows 심각, 높음, 중간, 낮음 are Critical, High, Medium, Low | The findings export |
| 취약점 상세 | Vulnerability details | The findings export |
| 유형, 상태, 소속 작업, 발견 시각 | Type, status, the task it belongs to, the time it was found | The findings export |
| 개요, 증거, 상세 보고서 | Summary, evidence, detailed report ("개요" appears in the split export and in the CSV) | The findings export |
| 이름 | Name (a column of the CSV) | The findings export |
| 트래픽 증거 개수, 트래픽 증거 ID | The number of traffic evidence items, the IDs of the traffic evidence (columns of the CSV) | The findings export |
| 관련 트래픽 증거 | Related traffic evidence (appears only when traffic is tied to the finding, or when the report is out of date) | The findings export |

The contents under a heading can be in another language. The finding's name, summary, and evidence come out in the language the worker wrote them in, and the detailed report comes out in the output language (`output_language`). One export can mix Korean headings, summaries in the worker's language, and a detailed report in Chinese. Before you hand it to anyone, you need to bring it into a language that the reader can read.

# Approvals: answer a request that waits for approval

The task's status stays `Exploring`. But one worker is not moving. An orange "1" is attached to "Approvals" in the sidebar. That worker is waiting for a person's reply.

![The Approval History screen. An orange 1 is on Approvals in the sidebar, and 1 pending approval appears next to the heading. Under Awaiting action, one Bash item sits as Pending](../images/screen-approvals-badge.png)

## Where requests arrive

Approval requests appear in two cases: a call that matched an `Ask the user` rule, and a call for which the model's judgment answered `ask` (if you set "On model failure" to `Switch to ask`, a failed judgment comes here too).

You can notice a request in three places.

- The sidebar's "Approvals". The number of waiting requests appears as an orange number.
- The "Intercept approval" tab of the task detail. It shows only that task's requests. In the list at the left of "Sessions" too, the row of a waiting worker gets a shield icon.
- A request that arises in the middle of a chat becomes a card in the conversation (according to the source; this book's verification did not try it in chat).

![The Intercept approval tab of the task detail. The heading is Interception Approval, and under Awaiting action, one Bash item sits as Pending](../images/screen-task-approval-tab.png)

While it waits, the worker that issued the call stays stopped. In the verification, the task's status stayed `running`.

## Answer it

Press the arrow at the left of a row, and the row opens. On the left is the tool's request (for `Bash`, the JSON holding `command`), and on the right is "Review status". It lists the rule's name, the reason, the "Source" of the decision, the time of the request, and the rule's name at that time ("Rule snapshot"). At the bottom are "Allow" and "Deny".

![An Awaiting action row that has been opened. The tool request JSON is on the left, and Review status with a black Allow button and a red Deny button is on the right](../images/screen-approvals-pending.png)

Press "Allow", and the tool runs and the worker moves on. In the verification, `curl` ran at the time of the press, and `HTTP/1.1 200 OK` came back to the worker. The history status became `Allowed`.

![The history after approval. Status is Allowed, and Decided at has a time. Below it, a denied item is listed as Denied](../images/screen-approvals-history.png)

Press "Deny", and the tool is not run, and the worker gets a sentence in the same frame as a refusal by `Intercept rules`: `人工审批未通过（用户拒绝或审批超时）`.

You can also answer through the API. Waiting requests are at `GET /api/intercept/pending`, and the answer goes to `POST /api/intercept/pending/{id}/decide`, with `allowed` or `denied` in `decision`.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/intercept/pending \
    | jq -c '.pending[] | {id,rule_id,task_id,agent_name,tool_name,status,reason}'
{"id":6,"rule_id":24,"task_id":"29","agent_name":"work#2 · #165","tool_name":"Bash","status":"pending","reason":"Needs a human: curl to acme-shop"}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/intercept/pending/6/decide -d '{"decision":"denied"}'
{"ok":true}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/intercept/pending/6/decide -d '{"decision":"allowed"}'
{"error":"이미 처리되었거나 존재하지 않는 승인입니다. 기록을 새로 고쳐 주세요"}
```

The second call is a second answer to a request that has already been answered. The error sentence is in Korean, and it means "this approval has already been processed or does not exist; refresh the history". The answer that arrived first is the valid one, and the second is refused here.

## When no answer comes

A wait ends in one of three ways.

- A person answers. That is what you saw above.
- If the rule has a timeout, when the time comes, the action you decided in advance (`Auto-deny` or `Auto-allow`) takes effect. The history status becomes `Timed out`. For the rule that was set to 8 seconds, the difference between the time the request appeared and the time it was decided was exactly 8 seconds.
- The worker is stopped. When a task that was waiting for approval was paused, the waiting request was closed as a refusal. The history status was `Denied`, the execution status was `not_executed`, and the reason held a Korean sentence meaning "the work was canceled".

For a rule with no timeout, the worker waits forever until a person answers. If a task that runs while nobody is around matches an `Ask the user` rule with no timeout, that worker does not move until an answer comes.

## Read the history

Under its heading, the screen has two filters. "Approval status" offers `Pending`, `Allowed`, `Denied`, and `Timed out`, and "Verdict source" offers `Model verdict` (the model's judgment) and `Rule verdict` (the rule's judgment).

The history contains not only the requests that waited for approval but also the records of the `Allow` and `Deny` decisions that rules and the model made. You can count afterwards the calls that passed without waiting and the calls that were stopped without waiting. A call that matched nothing and passed while the model's judgment was still disabled is not recorded.

| Column | Meaning |
|---|---|
| `#` | The record number |
| Tool | The tool's name |
| Source | The task number, and which intent of which worker (`work#1 · #145`). For a chat request, the conversation number |
| Matched rule | The name of the rule that matched, and the reason. A model judgment gets the label "Model verdict" |
| Parameters | The JSON of the tool's input |
| Status | `Pending`, `Allowed`, `Denied`, `Timed out` |
| Requested at, Decided at | The time of the request, and the time it was decided |

The API is `GET /api/intercept/history`. If you pass none of `page`, `size`, or the filter arguments, up to 200 records come back in a form with only `items` and `total`. If you pass them, `items`, `page`, `page_size`, and `total` come back (`size` is 1 to 100, and 20 by default).

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/intercept/history \
    | jq -c '.items[] | {id,rule_id,task_id,status,decision_source}'
{"id":6,"rule_id":24,"task_id":"29","status":"denied","decision_source":"rule"}
{"id":5,"rule_id":null,"task_id":"28","status":"allowed","decision_source":"model"}
{"id":4,"rule_id":null,"task_id":"27","status":"denied","decision_source":"model"}
{"id":3,"rule_id":null,"task_id":"26","status":"timeout","decision_source":"rule"}
{"id":2,"rule_id":null,"task_id":"25","status":"allowed","decision_source":"rule"}
{"id":1,"rule_id":null,"task_id":"24","status":"denied","decision_source":"rule"}
```

A row whose `rule_id` is `null` is one of two kinds. A row whose `decision_source` is `model` is a model judgment and never had a matched rule. A row whose `decision_source` is `rule` is one where the matched rule was deleted afterwards. The "Matched rule" column on the screen shows "The rule was not recorded or has been deleted" for both. For a row whose rule was deleted afterwards, the `audit` in the record's detail (`GET /api/intercept/history/{id}`) keeps the rule's name from the time of the decision.

If you open a row and press "View context and execution result", you can see what came before and after the call. The `audit` contains the rule's name, the first action (`initial_action`) and the final action (`effective_action`), the SHA-256 of the input, part of the conversation at that time (not kept for calls that were allowed; from reading the source), and the tool's output. The execution status appears as one of the following.

| On screen | Meaning |
|---|---|
| Not started yet | Waiting for approval, and has not run yet |
| Not executed | Refused or timed out, so it was not run |
| Allowed, awaiting execution result | It was allowed, but the result has not come yet |
| Execution succeeded, Execution failed | It ran, and succeeded or failed |
| Execution result unknown, Couldn't correlate execution result | Calls with the same arguments were made at the same time, so the result cannot be tied to any one of them |

The events before and after execution can be fetched with `GET /api/intercept/history/{id}/execution`. For a task that was approved, two came back: `tool_use` and `tool_result`. A model judgment also keeps the input that was sent to the model at the time of the judgment ("Model review input").

## What to know

- A reason sentence in the history is in the language you wrote it in, if you wrote it in the rule. The sentences that ARTEX creates are in Korean. The framing sentence that goes back to the worker is in Chinese.
- The history is stored in the `intercept_pending` table of the database. Deleting a rule does not delete the records. Deleting a conversation also deletes the approval records of that conversation (according to the source).

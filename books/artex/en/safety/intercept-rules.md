# Intercept rules: stop a tool run and check it

A worker has put together a `curl` to the target. Before it runs, you want a person to look at it once. Or you want to stop it without looking. Right before a tool is called, rules check the call and sort it into one of three: pass, refuse, or ask a person. "Intercept rules" in the sidebar is the screen where you place those rules (the screen's heading is "Command interception").

## The interception scope

At the top of the screen is the "Interception scope" band. Only the tools listed here go through the rules and the model's judgment, and other tools pass straight through. Only the calls of workers and conversation agents are subject to interception (from reading the source; described under "What to know"). Eight tools are included at first.

| Dialog group | Included in the scope at first | Not in the scope |
|---|---|---|
| Execution | `Bash`, `WebFetch`, `web_search`, `shell_open`, `shell_send` | `shell_read`, `shell_close`, `shell_list` |
| Write/Edit | `Write`, `Edit`, `MultiEdit` | None |
| System tools | None | ARTEX's system tools |
| Custom tools | None | Custom tools that were added |

Press "Adjust scope", and these four groups appear in a dialog. You switch each tool on or off and save with "Save". The API is `GET` and `PUT` on `/api/intercept/tool-config`.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/intercept/tool-config
{"enabled_tools":["Bash","WebFetch","web_search","shell_open","shell_send","Write","Edit","MultiEdit"]}
```

Tools outside the scope are not subject to rules or to the model's judgment. ARTEX's system tools and any custom tools you added pass through as they are until you turn them on in the "System tools" and "Custom tools" groups (the screen's description says "other tools pass straight through").

## How to write a rule

![The Command interception page. At the top are the eight tools in the interception scope, and below them is the list of rules with columns for priority, name, target, type, pattern, action, and on/off](../images/screen-intercept-rules.png)

Add a rule with "Add rule" at the top right.

![The Add rule sheet. Fields for name, priority, match target, match type, pattern, action, rejection message, and whether to enable the rule line up vertically](../images/screen-intercept-editor.png)

| Field | Meaning |
|---|---|
| Name | The rule's name. It appears in the history |
| Priority | The priority. Larger values are checked first. The initial value is 0 |
| Match target | `tool_name` (the tool's name) or `tool_input` (the JSON of the tool's input) |
| Match type | `String contains` (contains the string; case-sensitive) or `Regex` (a Go regular expression; `(?i)` can be used) |
| Pattern | The string or the regular expression to match |
| Interception action | `Allow`, `Deny`, `Ask the user` |
| Rejection message | The sentence returned to the model on `Deny`. If left empty, a default sentence in Korean that contains the rule's name is used |

`tool_input` matches against the JSON of the tool's arguments, turned into a string as it is. For `Bash` it has the form `{"command": "curl -si … "}`. Quotation marks and line breaks stay as JSON escapes.

Rules are checked in descending order of priority, and only the first one that matches takes effect. The rest are not looked at. There are three actions.

- `Allow`: lets the call through immediately. Rules of lower priority are not looked at.
- `Deny`: stops the call and returns the "Rejection message" to the model.
- `Ask the user`: stops the call and waits for a person's answer. This is explained in the next section and in [Approvals: answer a request that waits for approval](approvals.md).

A call that matches an `Allow` skips every rule of lower priority. The built-in rules have priorities 100, 90, and 80. If you add an `Allow` with a priority such as 150 and a broadly matching pattern, the built-in denies do not work on the calls that match that `Allow`.

A rule you add takes effect immediately. With the API, `/api/intercept/rules` lets you list, add, update (`PUT /api/intercept/rules/{id}`), delete, and toggle on and off (`POST /api/intercept/rules/{id}/toggle`).

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/intercept/rules \
    -d '{"name":"lab: no curl to acme-shop","enabled":true,"priority":150,"match_target":"tool_input","match_type":"regex","pattern":"curl .*acme-shop","action":"deny","message":"Blocked by the lab policy: do not run curl against acme-shop.","timeout_enabled":false,"timeout_seconds":0,"timeout_action":"deny"}' \
    | jq -c '{id,name,priority,action,match_target,match_type,pattern}'
{"id":21,"name":"lab: no curl to acme-shop","priority":150,"action":"deny","match_target":"tool_input","match_type":"regex","pattern":"curl .*acme-shop"}
```

After this rule was added, a task was run. The worker's `Bash` was not executed and was recorded as a failure.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/commands?task=24&size=50' \
    | jq -r '.commands[] | select(.tool=="Bash") | "error=\(.is_error)\n\(.output)"'
error=true
Blocked by hook: 【ARTEX 平台管控·非目标防御】此调用被平台拦截。原因：Blocked by the lab policy: do not run curl against acme-shop.。此操作被禁止。
```

The sentence returned to the model is wrapped by ARTEX in a Chinese frame. It means "refused by the platform's controls, not by the target's defenses; this operation is prohibited". According to a comment in the source, it is written this way so that the model does not mistake it for a refusal by the target's WAF and try to get around it. The "Rejection message" that you write goes in after `原因：`. When tested with a rule that was saved with an empty message, what came back was `原因：가로채기 규칙 [lab: deny, empty message] 에 따라 이 도구를 실행할 수 없습니다`. It is Korean, and it means "this tool cannot be run because of the interception rule [name]".

## The rules that come built in

There are twenty rules built in from the start. All are `Deny`, they match `tool_input` with regular expressions, and their names begin with `[内置]` and are in Chinese. Nineteen are on, and only one (`[内置] 数据外泄管道`, the route that leaks data outward) is off.

| Priority | Count | What it stops |
|---|---|---|
| 100 | 10 | `rm -rf`, deleting important system directories, `mkfs`, overwriting devices with `dd`, fork bombs, `shutdown` and `reboot`, killing all processes, `shred` and `wipe`, flushing the whole firewall, and destructive system commands |
| 90 | 4 | SQL `DROP DATABASE`, `TABLE`, and `SCHEMA`, SQL `TRUNCATE`, MongoDB `drop`, Redis `FLUSHALL` and `FLUSHDB` |
| 80 | 6 | `DELETE` requests with `curl` and `wget`, `DELETE` with Python HTTP clients, `DELETE` declarations inside scripts, API paths that delete or empty in bulk, API paths of the delete kind, and a route that leaks data outward (off) |

Every one of them is a regular expression against the command string. They do not match calls that produce the same effect in a different form. `Write` and `Edit` are also in the scope, and their `tool_input` includes the content to be written, so the content of a script can match a pattern.

## Timeout, and the model's judgment

For an `Ask the user` rule, you can decide what happens when no answer comes. Turn on "Use approval timeout", and choose the number of seconds to wait and the action after the timeout (`Auto-deny` or `Auto-allow`). If you turn it off, the rule waits forever until a person answers or the worker is stopped. When you create a new rule on the screen, this field starts turned on, with 60 seconds and `Auto-deny`. If you omit the timeout fields in the API, it is off (from reading the source).

When a task was run with a rule that auto-denies after 8 seconds, the worker's `Bash` received the following sentence after an 8-second wait.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/commands?task=26&size=50' \
    | jq -r '.commands[] | select(.tool=="Bash") | .output'
Blocked by hook: 【ARTEX 平台管控·非目标防御】此调用被平台拦截。原因：人工审批未通过（用户拒绝或审批超时）。此操作被禁止。
```

`人工审批未通过（用户拒绝或审批超时）` means "the human approval did not pass (the user refused, or the approval timed out)". A refusal and a timeout come back to the model as the same sentence, but the history separates them as `denied` and `timeout`.

The "Model settings" tab has "Model fallback approval". Of the calls of tools in the scope, only those that match no rule are judged by a model. It is disabled by default. When you turn it on, the model sorts each call into one of `allow`, `ask`, and `deny`.

![The Model settings tab. The Model fallback approval item is shown in the disabled state](../images/screen-intercept-model.png)

The default prompt is in Chinese and is about 4,500 characters long. It gives the model the role of "a judge of operational safety within an approved penetration test" and narrows it to a single question: does this call cause irreversible destruction to the target's real assets, or put real users into a state where they cannot use the service? If it does, the answer is `DENY`. If it is plainly an ordinary attack, reconnaissance, or a read that does not, the answer is `ALLOW`. If there is not enough information to judge and a wrong call would cause actual destruction, the answer is `ASK`. You can rewrite the prompt on the screen.

| Setting | Default | Meaning |
|---|---|---|
| Approval model | Follow active setting | The profile used for the judgment. It follows the active one on the [LLM](../llm/README.md) page |
| Model judgment timeout | 15 seconds | How long to wait for the model's answer |
| On model failure | `Allow` | The action when the model fails (an error, a timeout, or an answer that cannot be read as a judgment): `Allow`, `Switch to ask`, or `Deny` |
| Approval wait timeout | 300 seconds | How long to wait for a person when the model answers `ask` |
| Default action after timeout | `Deny` | The action when that time runs out |

What happens when the model cannot answer was checked on the real system, for both settings. The stub does not answer in the judgment format, so the judgment becomes an unreadable answer.

- When "On model failure" was `Deny`, the worker's `Bash` was refused. The history kept `denied`, the judgment's source `model`, and the reason that the judgment's format was invalid. The reason sentence is in Korean.
- When "On model failure" was the default `Allow`, the same `Bash` went through, and the history kept `allowed` and `model`.

That is, with the default settings, a call for which the model went down or answered in the wrong format is not stopped. If you use interception as the last line of defense for safety, change the setting to `Deny` or `Switch to ask`. The judgment sends the contents of the call to the LLM provider. If you cannot let information about the target leave, choose a model on your own machine.

## What to know

- Rules look at the command string. They do not look at the result of running it or at where the network leads. To stop traffic itself, layer a closed route on top.
- Tools outside the scope pass through. Rules do not apply to MCP tools. They do not apply to custom tools or ARTEX's own system tools by default (they do if you turn them on with "Adjust scope").
- Only the calls of workers and conversation agents go through interception. The planner and the Main agent also have base tools such as `Bash`, but their calls do not go through interception (from reading the source; not run).
- The built-in rules can be deleted or turned off. If a rule you added has a high priority, the rules of lower priority are not looked at.
- When you delete a rule, the history rows lose their tie to that rule (`rule_id`). The screen's "Matched rule" then shows "The rule was not recorded or has been deleted".

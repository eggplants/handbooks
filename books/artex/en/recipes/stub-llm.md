# Check the screens and the flow without a model

You want to look through ARTEX's screens before you have prepared an API key. Or you want to try, many times and at no cost, only the mechanisms around ARTEX, such as the API, notifications, and backups. In that case, seat a stub in the LLM's seat, one that answers according to a fixed script. The examples in this book were run with a script based on this stub.

The stub is small. It is one HTTP server that answers OpenAI-compatible `POST /v1/chat/completions`, plus one script that holds the per-role answers, both in Python. The two files together are 235 lines, and no outside service is used. The code of the target `acme-shop`, and the procedure to start everything inside a closed network, are in [Build a closed lab with `docker network create --internal`](isolated-lab.md).

## Telling who is calling by the set of tools

ARTEX changes the set of tools it hands over for each agent. The stub looks at the names in the request's `tools` and learns who made the call. The counts below come from the requests sent by the smallest task.

| Role | The mark that identifies it | Number of tools |
|---|---|---|
| Splitting goals (goals) | Has `set_goals` and does not have `add_intent` | 3 |
| Planning (planner) | Has `add_intent` and `prove_goal` | 40 |
| Investigating (worker) | Has `record_fact` and does not have `add_intent` | 27 |
| Writing the report (reporter) | Has `update_finding_report` | 23 |

The other roles (the Chat's main agent, and the retest) also have different sets of tools. They are not in this script. For a role that is not in the script, the stub returns just one sentence, `stub: acknowledged`.

The examples in this book were run with an extended version of the script shown here. The extended script adds the roles for the finding retest and Chat (`retester` and `main`), and it names the finding `Server header discloses the implementation and its version`, which is longer than the name in the script shown here. The script shown here runs only the basic flow of goals, planning, investigation, and report, so if you run it as it is, the finding gets the shorter name.

The stub remembers nothing. ARTEX sends the whole conversation with every call. The script reads the past calls and results in it and decides what to do next. The same request always gets the same answer.

## The stub's server

`stub_llm.py` does three things. It records each request's body, one per line, in `/lab/requests.jsonl`. For `GET .../models`, it returns one model name (used by the refresh button of "Model" on the screen). For `POST .../chat/completions`, it returns the script's answer as non-streaming JSON.

```python
"""OpenAI-compatible stub LLM for ARTEX (lab use only)."""
import json
import time
from http.server import BaseHTTPRequestHandler as Base
from http.server import ThreadingHTTPServer

import script

LOG = "/lab/requests.jsonl"

def completion(message, finish):
    return {
        "id": "chatcmpl-stub", "object": "chat.completion",
        "created": int(time.time()), "model": "stub-model",
        "choices": [{"index": 0, "message": message,
                     "finish_reason": finish}],
        "usage": {"prompt_tokens": 100, "completion_tokens": 10,
                  "total_tokens": 110},
    }

class Handler(Base):
    def send_json(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.endswith("/models"):
            model = {"id": "stub-model", "object": "model"}
            body = {"object": "list", "data": [model]}
            self.send_json(200, body)
        else:
            self.send_json(404, {"error": {"message": "no"}})

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(size) or b"{}")
        with open(LOG, "a") as f:
            f.write(json.dumps(body) + "\n")
        if not self.path.endswith("/chat/completions"):
            self.send_json(404, {"error": {"message": "no"}})
            return
        tools = {t["function"]["name"]
                 for t in body.get("tools", [])}
        msgs = body["messages"]
        message, finish = script.decide(msgs, tools)
        self.send_json(200, completion(message, finish))

    def log_message(self, fmt, *args):
        print(self.command, self.path, flush=True)

ThreadingHTTPServer(("0.0.0.0", 9000), Handler).serve_forever()
```

## The script

`script.py` goes in the same directory as `stub_llm.py`. It is long, so it is shown in four parts. Write them one after another into one file, in this order.

The first part is the utilities. `say` builds an answer that is only a sentence, and `call` builds an answer that is a tool call. The call IDs are made from the time so that they do not collide within a conversation. `called` and `result_of` read the past calls in the conversation and their results. `overview` takes out of the conversation the overview (JSON) that is handed to the planning and investigating roles.

```python
"""Script for the stub: one GET to the top page, nothing more."""
import json
import re
import time

TARGET = "http://acme-shop:8080/"
GOAL = ("Record what the response headers of " + TARGET
        + " reveal about the server")

def text_of(msg):
    content = msg.get("content")
    if isinstance(content, list):
        return " ".join(p.get("text", "") for p in content)
    return content or ""

def say(text):
    return {"role": "assistant", "content": text}, "stop"

def call(*calls):
    stamp = time.time_ns() % 10**9
    tool_calls = [
        {"id": "call_%d_%d" % (stamp, i), "type": "function",
         "function": {"name": name,
                      "arguments": json.dumps(args)}}
        for i, (name, args) in enumerate(calls)]
    msg = {"role": "assistant", "content": None,
           "tool_calls": tool_calls}
    return msg, "tool_calls"

def called(msgs, name):
    return any(c["function"]["name"] == name
               for m in msgs for c in m.get("tool_calls") or [])

def result_of(msgs, name):
    ids = {c["id"]: c["function"]["name"]
           for m in msgs for c in m.get("tool_calls") or []}
    out = None
    for m in msgs:
        if m.get("role") != "tool":
            continue
        if ids.get(m.get("tool_call_id")) == name:
            out = text_of(m)
    return out

def overview(msgs):
    decoder = json.JSONDecoder()
    for m in reversed(msgs):
        if m.get("role") != "user":
            continue
        text = text_of(m)
        pos = text.find("\n{")
        while pos >= 0:
            try:
                obj, _ = decoder.raw_decode(text[pos + 1:])
                if isinstance(obj, dict) and "goals" in obj:
                    return obj
            except ValueError:
                pass
            pos = text.find("\n{", pos + 1)
    return None
```

The second part is the decision of the role, and the branching.

```python
def role_of(tools):
    if "update_finding_report" in tools:
        return "reporter"
    if "set_goals" in tools and "add_intent" not in tools:
        return "goals"
    if "add_intent" in tools and "prove_goal" in tools:
        return "planner"
    if "record_fact" in tools and "add_intent" not in tools:
        return "worker"
    return "other"

def decide(msgs, tools):
    role = role_of(tools)
    if role == "goals":
        return goals(msgs)
    if role == "planner":
        return planner(msgs)
    if role == "worker":
        return worker(msgs)
    if role == "reporter":
        return reporter(msgs)
    return say("stub: acknowledged")
```

The third part is the goal-splitting role and the planning role. The goal role registers the constraints, the goals, and the scope all at once in its first call. The planning role tells three situations apart. If the investigation has not been done yet, it issues one investigation (`add_intent`). If an investigation is running, it waits. When the evidence of the investigation is all in, it proves that the goal was met (`prove_goal`).

```python
def goals(msgs):
    if called(msgs, "set_goals"):
        return say("Registered the goal and the scope.")
    rules = ["Contact only acme-shop:8080.",
             "Send read-only GET requests."]
    return call(
        ("set_constraints", {"constraints": [
            {"type": "deny", "text": t} for t in rules]}),
        ("set_goals", {"goals": [{"text": GOAL}]}),
        ("add_task_scope", {
            "entries": [{"kind": "subdomain",
                         "value": "acme-shop"}],
            "reason": "The description names only this host."}),
    )

def planner(msgs):
    if called(msgs, "add_intent") or called(msgs, "prove_goal"):
        return say("Done for this round.")
    ov = overview(msgs)
    if ov is None:
        return say("No overview was given; nothing to add.")
    if ov.get("open_intents") or ov.get("running_intents"):
        return say("An intent is in flight. Waiting for it.")
    items = ov.get("goals", [])
    todo = [g for g in items if g.get("state") != "met"]
    if not todo:
        return say("Every goal is met.")
    if not ov.get("done_intents_total"):
        return call(("add_intent", {"intents": [{
            "summary": "Send one GET request to " + TARGET
                       + " and record the response headers.",
            "priority": 5}]}))
    evidence = None
    for f in ov.get("finding_list") or []:
        evidence = f.get("id") or f.get("node_id")
        if evidence:
            break
    if evidence is None:
        return say("The worker produced no evidence yet.")
    return call(("prove_goal", {
        "goal_id": todo[0]["id"], "evidence_id": evidence,
        "reason": "The recorded headers answer the goal."}))
```

The fourth part is the investigating role and the report-writing role. The investigating role reads the top page just once with `curl`, and records the `Server` header as a fact (`record_fact`) and as a finding (`report_finding`). The report role checks the finding's traffic, and then writes a short report.

```python
def server_header(output):
    for line in output.splitlines():
        if line.lower().startswith("server:"):
            return line.split(":", 1)[1].strip()
    return ""

def worker(msgs):
    ov = overview(msgs) or {}
    intent = (ov.get("running_intents") or [{}])[0].get("id", 0)
    if not called(msgs, "Bash"):
        cmd = "curl -si --max-time 10 " + TARGET + " | head -n 8"
        return call(("Bash", {"command": cmd}))
    out = (result_of(msgs, "Bash") or "").strip()
    server = server_header(out)
    if not called(msgs, "record_fact"):
        return call(("record_fact", {
            "intent_id": intent, "confidence": "observed",
            "summary": "GET / returns 200 and a Server header "
                       "(%s)." % server,
            "detail": "One GET returned HTTP 200. The Server "
                      "header reads '%s'." % server,
            "evidence": "GET %s -> Server: %s" % (TARGET, server),
        }))
    if not called(msgs, "report_finding"):
        return call(("report_finding", {
            "intent_id": intent, "severity": "low",
            "vulnclass": "Information disclosure",
            "name": "Server header discloses the implementation",
            "summary": "The response has 'Server: %s'." % server,
            "evidence": out[:600],
        }))
    return say("Recorded the Server header.")

def reporter(msgs):
    users = " ".join(text_of(m) for m in msgs
                     if m["role"] == "user")
    pat = r'"finding_id":"(\d+)","finding_node_id":"(\d+)"'
    found = re.search(pat, users)
    fid, node = ("0", 0)
    if found:
        fid, node = found.group(1), int(found.group(2))
    if not called(msgs, "get_finding_traffic"):
        return call(("get_finding_traffic", {"finding_id": fid}))
    if not called(msgs, "update_finding_report"):
        report = (
            "## Server header discloses the implementation\n\n"
            "**Severity:** low\n\n"
            "A GET request to `" + TARGET + "` returned a "
            "`Server` header that names the HTTP server.\n")
        return call(("update_finding_report", {
            "finding_id": node, "report": report,
            "evidence_version": 0}))
    return say("Saved the report for finding %s." % fid)
```

The script only reads the target and attacks nothing. The value of the `Server` header is taken from the target's actual response. The script writes the wording of the finding, but the value that grounds it is real.

## Run it

The startup procedure is in [Build a closed lab with `docker network create --internal`](isolated-lab.md). After it starts, create a task. Either "New task" on the screen or the script from [Create a task from the API with `curl` and `jq`](api-task.md) will do. It ends in a few seconds.

You can count, from the stub's record, how many requests each role sent and how large they were. Put the following short script at `lab/roles.py`.

```python
import json
import script

def size(obj):
    return len(json.dumps(obj, ensure_ascii=False))

for line in open("lab/requests.jsonl"):
    body = json.loads(line)
    tools = body.get("tools", [])
    names = {t["function"]["name"] for t in tools}
    print("%-9s msgs=%d chars=%5d tools=%2d schema=%5d" % (
        script.role_of(names), len(body["messages"]),
        size(body["messages"]), len(tools), size(tools)))
```

After one task ended, the record looked like this.

```console
$ python3 lab/roles.py
goals     msgs=3 chars= 2802 tools= 3 schema= 2252
goals     msgs=7 chars= 3886 tools= 3 schema= 2252
planner   msgs=3 chars= 7291 tools=40 schema=27309
planner   msgs=5 chars= 7646 tools=40 schema=27309
worker    msgs=3 chars= 3742 tools=27 schema=21729
worker    msgs=5 chars= 4213 tools=27 schema=21729
worker    msgs=7 chars= 4760 tools=27 schema=21729
worker    msgs=9 chars= 5661 tools=27 schema=21729
reporter  msgs=3 chars= 4353 tools=23 schema=15899
planner   msgs=3 chars= 8008 tools=40 schema=27309
reporter  msgs=5 chars= 4667 tools=23 schema=15899
planner   msgs=5 chars= 8349 tools=40 schema=27309
reporter  msgs=7 chars= 5160 tools=23 schema=15899
```

The goal role made 2 calls, the planning role 4, the investigating role 4, and the report role 3, for 13 calls in all. Within one conversation, `msgs` grows with each call, because ARTEX adds the previous answer and the tool results and continues the same conversation. One tool call adds 2; the goal role calls three tools at once, so it adds 4 (3 to 7). The planner's 4 calls are two conversations (3 to 5, twice).

## Turn off streaming

ARTEX's default is streaming. The stub does not speak SSE. If streaming stays enabled, ARTEX cannot read the stub's answer. When the connection test was sent with `streaming:true`, this was the result.

```console
$ jq -n '{provider:"openai", model:"stub-model", base_url:"http://llm:9000/v1",
    api_key:"local", streaming:true}' | api -X POST $BASE/api/llm/test -d @-
{"error":"模型无回复内容（请求已通，但未返回任何文本）","ok":false}
```

The error sentence means "the model's reply was empty: the request went through, but no text came back". The stub's side has a record of receiving the request (`POST /v1/chat/completions` in `docker logs llm`), and ARTEX's own log shows `HTTP 200`, so the communication did go through. ARTEX tried to read it in the SSE form and got nothing.

If you create a task in this state, the task stays `running` and does not move forward. The server's log has a line saying that the goal decomposition was empty.

```console
$ docker logs artex 2>&1 | grep goals
2026/12/10 00:14:13 [goals] task 3: LLM 目标拆解无产出，回退为「原始目标作为单目标」
```

It means "the goal decomposition returned nothing, so the original goal is used as a single goal". After that, the planning role cannot move forward either, for the same reason.

To fix it, turn off streaming: if you pass the setting through an environment variable, add `ARTEX_LLM_STREAM=false` and re-create the `artex` container (environment variables are read only at startup, and an active profile takes precedence over them). If you use a profile on the screen, turn off "Streaming output" and save the profile again. If you save the profile again, it takes effect on running tasks immediately. The task that had stalled became `done` 8 seconds after the profile was saved again.

## Rewrite the script

You can produce the behavior you want to see by adding functions to the script. The stub reads `script.py` only once, at startup. After you rewrite it, restart the stub's container.

```console
$ docker restart llm
```

As an example of having the target receive one more request, add a `WebFetch` call before the `Bash` call of `worker`.

```python
    if not called(msgs, "WebFetch"):
        return call(("WebFetch", {"url": TARGET}))
    if not called(msgs, "Bash"):
```

The result of `WebFetch` is the target's page turned into Markdown. The following string came back to the script.

```text
[200 OK] http://acme-shop:8080/
Server: BaseHTTP/0.6 Python/3.12.16
# Acme Shop
[About](/about)
```

The target's access log received two `GET /` during this task: one from `WebFetch` and one from `curl`. The observation in [What ARTEX leaves on a target](../defense/traces.md) was made with this addition.

To imitate a slow model, add `time.sleep(40)` at the beginning of `do_POST` in `stub_llm.py`. The timeout of the connection test in [Connect an OpenAI-compatible local model](local-llm.md) was observed with this addition.

## What this stub can and cannot confirm

What it can confirm is the behavior on ARTEX's side. The screens' displays, how the task status moves, the saving of findings and reports, the API, notifications, backups, and the update screen behave the same way with scripted input.

What it cannot confirm is the model's behavior. What an agent tries against a real target, how prompt tuning works, how a model recovers when it gets a tool's arguments wrong, the cost, and the speed cannot be learned from the stub. The sentences the agents write and the contents of findings are also different from a real model's.

## What to know

- The stub decides the next answer from the whole conversation each time. It remembers nothing.
- Who is calling is told by the names in `tools`.
- Turn off streaming. If you do not, ARTEX cannot read the stub's answer, and the task does not move forward.
- After you rewrite the script, restart the stub.
- The stub does not check keys. Put any non-empty string in the key field.
- It is not a substitute for a real model. It confirms only the behavior on ARTEX's side.

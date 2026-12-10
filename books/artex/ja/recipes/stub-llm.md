# モデルなしで画面と流れを確かめる

API キーを用意する前に、ARTEX の画面を一通り見たい。あるいは API や通知やバックアップのような、ARTEX の周りの仕組みだけを、費用をかけずに何度も試したい。そのときは、LLM の席に、決まった台本どおりに答えるスタブを座らせる。本書の実行例はこのスタブをもとにした台本で動かした。

スタブは小さい。OpenAI 互換の `POST /v1/chat/completions` に答える HTTP サーバーが一つと、役割ごとの台本が一つで、どちらも Python である。二つのファイルを合わせて 235 行で、外のサービスは何も使わない。標的 `acme-shop` のコードと、全体を閉じたネットワークの中で起動する手順は、[「`docker network create --internal` で閉じた検証環境を作る」](isolated-lab.md)にある。

## 誰の呼び出しかを、ツールの組で見分ける

ARTEX はエージェントごとに、渡すツールの組を変える。スタブは要求の `tools` に入った名前を見て、呼んだのが誰かを知る。最も小さなタスクが送った要求で、数えた。

| 役割 | 見分ける印 | ツールの数 |
|---|---|---|
| 目標を分ける（goals） | `set_goals` があって、`add_intent` がない | 3 |
| 計画する（planner） | `add_intent` と `prove_goal` がある | 40 |
| 調べる（worker） | `record_fact` があって、`add_intent` がない | 27 |
| 報告書を書く（reporter） | `update_finding_report` がある | 23 |

ほかの役割（Chat の主エージェントや、再テスト）も、それぞれ違うツールの組を持つ。この台本には入れていない。台本にない役割には `stub: acknowledged` という一文だけを返す。

本書の実行例はここに示す台本を広げた台本で動かした。広げた台本には、所見の再テストと Chat の役割（`retester` と `main`）が足してあり、所見の名前も `Server header discloses the implementation and its version` と、ここに示すものより長い。ここに示す台本が動かすのは、目標、計画、調査、報告書の基本の流れだけで、そのまま動かすと、所見の名前は短くなる。

スタブは何も覚えない。ARTEX は呼び出しのたびに、会話の全体を送ってくる。台本はその中の過去の呼び出しと結果を読んで、次にすることを決める。同じ要求には、いつも同じ答えが返る。

## スタブのサーバー

`stub_llm.py` は、三つのことをする。要求の本文を `/lab/requests.jsonl` に一行ずつ記録する。`GET .../models` に、モデル名を一つ返す（画面の「Model」の更新のボタンが使う）。`POST .../chat/completions` には、台本の答えを、非ストリーミングの JSON で返す。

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

## 台本

`script.py` は、`stub_llm.py` と同じディレクトリに置く。長いので、四つに分けて示す。この順に、一つのファイルへ続けて書く。

一つ目は道具である。`say` は文だけの答え、`call` はツールの呼び出しの答えを作る。呼び出しの ID は会話のあいだで重ならないように、時刻から作る。`called` と `result_of` は会話の中の過去の呼び出しと、その結果を読む。`overview` は、計画役と調べる役に渡される概況（JSON）を、会話から取り出す。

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

二つ目は役割の判定と、分かれ道である。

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

三つ目は目標を分ける役と、計画する役である。目標の役は最初の呼び出しで、制約、目標、範囲を、一度に登録する。計画の役は三つの場面を区別する。調査がまだなら、調査を一つ出す（`add_intent`）。調査が走っていれば、待つ。調査の証拠が出そろえば、目標を満たしたと証明する（`prove_goal`）。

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

四つ目は調べる役と、報告書を書く役である。調べる役は `curl` で最上位のページを一度だけ読み、`Server` ヘッダーを、事実（`record_fact`）と所見（`report_finding`）として記録する。報告書の役は所見の通信を確かめてから、短い報告書を書く。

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

台本は標的を読むだけで、何も攻撃しない。`Server` ヘッダーの値は標的の実際の応答から取る。所見の文面は台本が書くが、その根拠の値は本物である。

## 動かす

起動の手順は [「`docker network create --internal` で閉じた検証環境を作る」](isolated-lab.md)にある。起動したら、タスクを作る。画面の「New task」でも、[「`curl` と `jq` で API からタスクを作る」](api-task.md)のスクリプトでもよい。数秒で終わる。

どの役割が何回、どれだけの大きさの要求を送ったかは、スタブの記録から数えられる。次の短いスクリプトを `lab/roles.py` として置く。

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

一つのタスクが終わったあとの記録は、次のようになった。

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

目標の役が 2 回、計画の役が 4 回、調べる役が 4 回、報告書の役が 3 回で、合わせて 13 回の呼び出しである。同じ会話の中では、呼び出しのたびに `msgs` が増える。ARTEX が前の答えとツールの結果を足して、同じ会話を続けているからである。ツールを一つ呼べば 2 つ、目標の役のように三つを一度に呼べば 4 つ増える（3 から 7）。計画の役の 4 回は二つの会話（3 から 5 が二回）である。

## ストリーミングを切る

ARTEX の既定はストリーミングである。スタブは SSE を話さない。ストリーミングが有効なままだと、ARTEX は、スタブの答えを読めない。接続の試験を、`streaming:true` で打つと、次のようになった。

```console
$ jq -n '{provider:"openai", model:"stub-model", base_url:"http://llm:9000/v1",
    api_key:"local", streaming:true}' | api -X POST $BASE/api/llm/test -d @-
{"error":"模型无回复内容（请求已通，但未返回任何文本）","ok":false}
```

エラーの文は「モデルの返事が空だった。要求は通ったが、本文が返らなかった」という意味である。スタブの側には、要求を受けた記録（`docker logs llm` の `POST /v1/chat/completions`）が残り、ARTEX のログにも `HTTP 200` と出るので、通信は通っている。ARTEX が SSE の形で読もうとして、何も取れなかった。

この状態でタスクを作ると、タスクは `running` のまま進まない。サーバーのログには、目標の分解が空だったという行が出る。

```console
$ docker logs artex 2>&1 | grep goals
2026/12/10 00:14:13 [goals] task 3: LLM 目标拆解无产出，回退为「原始目标作为单目标」
```

「目標の分解が何も返さなかったので、元の目標を一つの目標として使う」という意味である。そのあと、計画の役も、同じ理由で先へ進めない。

直すには、ストリーミングを切る。環境変数で渡しているなら、`ARTEX_LLM_STREAM=false` を付けて `artex` のコンテナを作り直す（環境変数は起動のときにだけ読まれ、有効なプロファイルがあれば、そちらが優先する）。画面のプロファイルなら、「Streaming output」をオフにして保存し直す。プロファイルを保存し直すと、動いているタスクにも、すぐに効く。止まっていたタスクは保存し直した 8 秒後に、`done` になった。

## 台本を書き換える

台本の関数を足せば、見たい動きを作れる。スタブは `script.py` を起動のときに一度だけ読む。書き換えたら、スタブのコンテナを再起動する。

```console
$ docker restart llm
```

標的にもう一つの通信を送らせる例として、`worker` の `Bash` の呼び出しの前に、`WebFetch` の呼び出しを足す。

```python
    if not called(msgs, "WebFetch"):
        return call(("WebFetch", {"url": TARGET}))
    if not called(msgs, "Bash"):
```

`WebFetch` の結果は標的のページを Markdown にしたものになる。台本には、次の文字列が返った。

```text
[200 OK] http://acme-shop:8080/
Server: BaseHTTP/0.6 Python/3.12.16
# Acme Shop
[About](/about)
```

標的のアクセスログにはこのタスクのあいだに、`GET /` が二つ届いた。`WebFetch` の一つと、`curl` の一つである。[「ARTEX が標的に残すもの」](../defense/traces.md)の観察は、この足し方で作った。

遅いモデルを真似るには、`stub_llm.py` の `do_POST` の先頭に `time.sleep(40)` を足す。[「OpenAI 互換のローカルモデルにつなぐ」](local-llm.md)の、接続の試験の時間切れはこの足し方で見た。

## このスタブで確かめられること、確かめられないこと

確かめられるのは、ARTEX の側の動きである。画面の表示、タスクの状態の移り方、所見と報告書の保存、API、通知、バックアップ、更新の画面などが、台本どおりの入力で、同じように動く。

確かめられないのは、モデルの側の振る舞いである。エージェントが本物の標的で何を試すか、プロンプトの調整がどう効くか、モデルがツールの引数を間違えたときの立て直し、費用、速さはスタブからは分からない。エージェントの書く文章や所見の中身も、本物のモデルのものとは違う。

## 知っておくこと

- スタブは会話の全体から、毎回、次の答えを決める。何も覚えない。
- 呼んだのが誰かは、`tools` の名前で見分ける。
- ストリーミングを切る。切らないと、ARTEX がスタブの答えを読めず、タスクが進まない。
- 台本を書き換えたら、スタブを再起動する。
- スタブは鍵を確かめない。鍵の欄には空でない任意の文字列を入れる。
- 実在のモデルの代わりにはならない。ARTEX の側の動きだけを確かめる。

# Skills、MCP、Tools: 道具を足す

カスタムツールの試し実行に、引数として `acme-shop; id` を渡した。命令の中に `id` を実行させる細工を入れたつもりだったが、出力は `host=acme-shop; id` という一行で、`id` は走らなかった。ARTEX は引数の値を単一引用符で包んでから命令に埋めている。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom/test \
    -d '{"kind":"command","exec":{"command":"printf \"host=%s\\n\" {host}","timeout_ms":5000},"params":{"host":"acme-shop; id"}}'
{"is_error":false,"output":"host=acme-shop; id\n"}
```

エージェントに新しい道具を渡す方法は、三つある。ツール、MCP サーバー、スキルで、どれも画面から足せて、どのエージェントに見せるかを選べる。

## 三つの置き場

| 置き場 | 渡すもの | 向いている使い道 |
|---|---|---|
| Tools | ARTEX が持つツールと、自分で作るカスタムツール | 手元のコマンドや HTTP API を、一つの道具として呼ばせる |
| MCP | 外の MCP サーバーが持つツール | すでに MCP で提供されているサービスを使う |
| Skills | 手順書（`SKILL.md` と添付のファイル） | 長い手順や、使い分けの知識を、必要なときだけ読ませる |

見せる先はエージェントごとに決める。[「Agents: プロンプトと道具を調整する」](agents.md)の「MCP」「Skill」「Tools」のタブでは、エージェントを選んで、そのエージェントに見せるものを決める。ここで説明するページでは道具を選んで、見せるエージェントを決める。同じ結びつきを、逆の側から編集する。

## Tools: 組み込みのツールを見る

サイドバーの「Tools」には、二つのタブがある。「System tools」は ARTEX が持つツールで、51 個ある。「Custom tools」は自分で足したもので、最初は空である。

![Tools のページ。System tools のタブに、add_company_scope、add_hint、add_intent などのカードが並び、それぞれに System のバッジ、呼ばれた回数、中国語の説明、結びついたエージェントの名前が出ている](../images/screen-tools.png)

カードには、ツールの名前、呼ばれた回数、説明の冒頭、結びついているエージェントが出る。説明はモデルに渡す文なので、中国語である。カードを押すと、編集のシートが開く。

| 欄 | 内容 |
|---|---|
| Tool description | モデルに渡す説明。書き換えられる |
| Parameters | 引数の一覧。名前、型、必須かどうかは読み取り専用で、説明と既定値だけを書き換えられる |
| Agent binding | このツールを渡すエージェント。チェックを入れたものだけが受け取る |
| Enabled | オフにすると、結びついていても渡さない |

「Restore default」を押すと、説明と既定値が、コードに入っている値に戻る。通信の記録に頼るツールには、シートに注意書きが出る。「System settings」で、通信の記録をオンにしてからでないと、エージェントに結びつけて有効にできない。

## カスタムツールを作る

「Custom tools」のタブの右上の「Create custom tool」から作る。種類は四つある。

| 種類 | 中身 | 向いている使い道 |
|---|---|---|
| `shell` | bash の環境の宣言。名前と説明だけを書く | nmap、sqlmap、ffuf のように、モデルが使い方を知っているツールを、bash から呼べると知らせる |
| `command` | シェルの命令のひな形。`{引数名}` の場所に値が入る | 決まった命令に、引数だけを変えて繰り返し使う |
| `script` | Python の本文。引数は、標準入力の JSON か、環境変数 `TOOL_引数名` で受け取る | 命令では書きにくい処理 |
| `http` | HTTP の要求。URL、ヘッダー、本文のどこにも `{引数名}` を書ける | 社内の API を叩く |

`shell` は、名前と説明が Bash ツールの説明に足されるだけで、実行の中身を持たない。`http` は、引数の JSON スキーマが必須で、`properties` に引数を一つ以上入れないと断られる。`script` は、[「System settings: 全体の既定値」](../system/settings.md)で決めた Python のインタープリターで動く。引数は標準入力の JSON と、環境変数 `TOOL_` に大文字の引数名を続けたもの（`host` なら `TOOL_HOST`）の両方で届く。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom/test \
    -d '{"kind":"script","exec":{"code":"import json,sys,os\nargs=json.load(sys.stdin)\nprint(\"host=\"+args.get(\"host\",\"\"), os.environ.get(\"TOOL_HOST\"))","timeout_ms":5000},"params":{"host":"acme-shop"}}'
{"is_error":false,"output":"host=acme-shop acme-shop\n"}
```

共通の欄はキー（`nmap_scan` のような、小文字で始めて、小文字、数字、アンダースコアだけで書く識別子）、説明、結びつけるエージェント、有効か、引数のスキーマ、`deferred` である。`deferred` は、使うことが少ないツールが多いときだけオンにする。スキーマをプロンプトに入れず、必要なときに検索させる。シートの「Run test」は保存せずに、いまのフォームの中身で一回だけ試す。

### 引数は、引用符で包んでから埋まる

`command` で `{host}` と書いた場所には、値が単一引用符で包まれて入る。値の中の `'` は `'\''` に直される。冒頭の例のように、`;` や `$(…)` を含む値も命令としては解釈されない。モデルが作った引数が、そのまま命令の区切りにならないための備えである。

この備えはひな形の側に引用符を書かないときだけ働く。画面の「Command template」の見出しにある例は `nmap -p '{ports}' '{target}'` のように、プレースホルダーを引用符で囲んでいるが、同じ形にすると、ARTEX が足す引用符と打ち消し合って、値が引用符の外に出る。冒頭の命令の `{host}` を `'{host}'` に変えて、同じ形の引数で試した。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom/test \
    -d '{"kind":"command","exec":{"command":"printf \"host=%s\\n\" '"'"'{host}'"'"'","timeout_ms":5000},"params":{"host":"acme-shop; echo INJECTED"}}'
{"is_error":false,"output":"host=acme-shop\nINJECTED\n"}
```

`; echo INJECTED` が命令として走り、`INJECTED` が出た。ひな形に引用符を書かなければ、同じ引数は `host=acme-shop; echo INJECTED` という一行の文字列のままである。引数をモデルが作る道具では、プレースホルダーを裸のまま書く。

### 作って、試して、消す

API では `POST /api/tools/custom` で作る。`agents` に、渡すエージェントのキーを並べる。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom \
    -d '{"key":"lab_head","description":"Fetch the response headers of one URL in the lab network.","schema":{"type":"object","properties":{"url":{"type":"string","description":"URL to request with HEAD"}},"required":["url"]},"agents":["worker"],"enabled":true,"kind":"command","exec":{"command":"curl -sI --max-time 10 {url}","timeout_ms":15000}}'
{"key":"lab_head"}
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/tools \
    | jq -c '.tools[] | select(.key=="lab_head") | {key,system,kind,enabled,agents,calls}'
{"key":"lab_head","system":false,"kind":"command","enabled":true,"agents":["worker"],"calls":0}
```

`POST /api/tools/custom/test` に、`kind`、`exec`、`params` を渡すと、保存していない定義を一回だけ走らせられる。応答は出力と、エラーかどうかである。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom/test \
    -d '{"kind":"command","exec":{"command":"curl -sI --max-time 10 {url}","timeout_ms":15000},"params":{"url":"http://acme-shop:8080/"}}' \
    | jq -c '{is_error, output:(.output|split("\n")[0:2])}'
{"is_error":false,"output":["HTTP/1.0 200 OK\r","Server: BaseHTTP/0.6 Python/3.12.16\r"]}
$ curl -s -X DELETE -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/tools/custom/lab_head
{"deleted":"lab_head"}
```

試し実行は ARTEX を動かしているコンテナの中で走る。作業ディレクトリは `/app/data`、実行するユーザーは `root` だった（`pwd; id -un` を試して確かめた）。

入力の誤りは保存の時点で断られる。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom \
    -d '{"key":"Bad-Key","description":"x","kind":"command","exec":{"command":"id"}}'
{"error":"key must start with a lowercase letter and may contain only lowercase letters, digits, and underscores"}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom \
    -d '{"key":"add_hint","description":"x","kind":"command","exec":{"command":"id"}}'
{"error":"This key already exists (built-in or custom tool)"}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom \
    -d '{"key":"lab_api","description":"x","kind":"http","exec":{"method":"GET","url":"http://acme-shop:8080/"}}'
{"error":"The http tool requires a parameter JSON Schema (it cannot be empty)"}
```

組み込みのツールと同じキーは、使えない。

エージェントの側にも、作る道具がある。`auto` には、`create_custom_tool`、`update_custom_tool`、`create_mcp`、`update_mcp`、`create_skill`、`update_skill_file` の六つが結びついている。

## MCP: 外のサーバーをつなぐ

サイドバーの「MCP」には、登録した MCP サーバーがカードで並ぶ。最初から、二つ入っている。どちらも無効である。

![MCP のページ。左端に Add MCP のカード、右に ScopeSentry（HTTP）と browser（STDIO）のカードが並び、それぞれに、有効のスイッチ、削除のボタン、Exposure scope のチェックボックスの列がある](../images/screen-mcp.png)

| 名前 | 方式 | 中身 |
|---|---|---|
| `ScopeSentry` | HTTP | ScopeSentry（資産の収集の基盤）の MCP。URL は空で、使う前に自分で入れる |
| `browser` | STDIO | `npx @playwright/mcp --headless`。ブラウザの操作をツールにする。「Traffic Capture」がオンのあいだは、ARTEX が `--proxy-server http://127.0.0.1:8788` と、記録用プロキシの CA 証明書を信頼させる環境変数 `NODE_EXTRA_CA_CERTS` を自動で足す（オフにすると外す。既定はオフ） |

カードの下の「Exposure scope」が、見せるエージェントの選択である。チェックを入れたエージェントに、そのサーバーのツールが渡る。名前の欄には、エージェントの名前が保存された中国語（たとえば、ワーカーは `执行`）や韓国語（報告書を書くエージェントは `보고서 작성`）のまま出て、Agents のページの英語の名前にはならない。

本書の検証で使ったイメージには、`node` と `npx` が入っていない。[「ARTEX の導入」](../intro/install.md)で書いたとおり、ソースからのビルドで、Node.js と Playwright を省いたためである。`browser` を有効にして更新すると、次の応答になった。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/mcp/2/refresh -d '{}'
{"error":"도구 발견에 실패했습니다: exec: \"npx\": executable file not found in $PATH"}
```

韓国語の前置きは「ツールの発見に失敗した」という意味である。stdio の方式は ARTEX のサーバーの中で、命令をそのまま実行する。使いたいコマンドはイメージに入れておく。公式の `Dockerfile` は Node.js と Playwright を入れる。

### サーバーを足す

「Add MCP」を押すと、「Add MCP server」のシートが開く。

| 欄 | 内容 |
|---|---|
| Transport | `stdio`（手元のプロセス）、`http`（遠くの Streamable HTTP）、`sse`（旧式）のどれか |
| Name | サーバーの名前。ツールの名前の一部になる |
| Command、Arguments | stdio のときだけ。引数は、空白で区切って並べる |
| Remote URL | http と sse のときだけ |
| Skip TLS certificate verification | 自己署名の証明書を使うサーバーのとき |
| Request headers | `KEY=VALUE` を一行ずつ。`Authorization=Bearer xxx` のように。http と sse のときの見出しで、stdio では、同じ欄が「Environment variables」になる |
| Environment variables | `KEY=VALUE` を一行ずつ。stdio のときの見出しで、API では、どちらも `env` に入る |

検証には標準入力と標準出力で JSON-RPC を話す、二十行ほどの Python を書いた。`echo` というツールを一つだけ持ち、渡された文字列をそのまま返す。

```python
import sys, json
def send(o):
    sys.stdout.write(json.dumps(o) + "\n"); sys.stdout.flush()
for line in sys.stdin:
    line = line.strip()
    if not line: continue
    m = json.loads(line); method = m.get("method"); i = m.get("id")
    if method == "initialize":
        send({"jsonrpc":"2.0","id":i,"result":{"protocolVersion":m["params"].get("protocolVersion","2024-11-05"),"capabilities":{"tools":{}},"serverInfo":{"name":"echo-lab","version":"0.0.1"}}})
    elif method == "tools/list":
        send({"jsonrpc":"2.0","id":i,"result":{"tools":[{"name":"echo","description":"Return the given text unchanged.","inputSchema":{"type":"object","properties":{"text":{"type":"string"}},"required":["text"]}}]}})
    elif method == "tools/call":
        send({"jsonrpc":"2.0","id":i,"result":{"content":[{"type":"text","text":m["params"]["arguments"].get("text","")}]}})
    elif i is not None:
        send({"jsonrpc":"2.0","id":i,"error":{"code":-32601,"message":"method not found"}})
```

これを `echo_mcp.py` として、ARTEX のコンテナに入れる。API では `POST /api/mcp` に、`args` を配列で渡す。有効な状態で足すと、ARTEX がその場でツールを探して、一覧を覚える。

```console
$ docker cp echo_mcp.py artex:/tmp/echo_mcp.py
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/mcp \
    -d '{"name":"echo-lab","transport":"stdio","command":"python3","args":["/tmp/echo_mcp.py"],"env":{},"enabled":true}'
{"id":3}
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/mcp/3/tools
{"tools":[{"name":"mcp__echo-lab__echo","description":"Return the given text unchanged."}]}
```

ツールの名前は `mcp__サーバー名__ツール名` になる。

見せる先はエージェントごとの公開範囲の API で変える。`PUT /api/agents/{key}/visibility` に、`mcp`（サーバーの番号の配列）と `skill`（スキルの名前の配列）を渡す。**この呼び出しは両方を丸ごと置き換える。** `skill` を省くと、そのエージェントのスキルが空になる。

```console
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/agents/worker/visibility -d '{"mcp":[3],"skill":["api-recon"]}'
{"ok":true}
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/agents | jq -c '.agents[] | select(.key=="worker") | {key,mcp_count,skill_count,tool_count}'
{"key":"worker","mcp_count":1,"skill_count":1,"tool_count":12}
```

一覧の応答の `env` は、値が伏せられずに返る。API キーを環境変数に入れたサーバーは、この API を読める人に、キーが見える。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/mcp | jq -c '.servers[] | select(.name=="env-test") | {id,env}'
{"id":4,"env":{"API_KEY":"abc-secret-123"}}
```

### エージェントには、どう見えるか

ソースによると、MCP のツールは、エージェントの最初のプロンプトに、スキーマごとは載らない。名前だけが「後回しのツール」の欄に並び、エージェントが検索の道具で中身を引いてから呼ぶ。サーバーに接続できないときは、ARTEX のログに `连接失败`（中国語で「接続失敗」）と出て、そのサーバーを飛ばして続く。

スキルが `mcps` でサーバーを指していると、そのサーバーのツールは、そのスキルが読み込まれるまで、鍵がかかる。スキルを読み込んだ時点で、鍵が開く。直接見せる設定と、スキルに結びつける設定が重なっているときは、スキル側が優先される。ここは、ソースを読んだだけで、実際のモデルでは動かしていない。

## Skills: 手順書を渡す

サイドバーの「Skills」はスキルの置き場である。「agentskills.io」の仕様に沿って、一つのスキルは `SKILL.md` を中心にしたフォルダになる。

![Skills のページ。左に New skill と Upload archive のボタンと api-recon、playwright-cli、scopesentry のフォルダが並び、右に、四つの数と、呼び出しの順位、最近の呼び出し、使われていないスキルの欄がある](../images/screen-skills.png)

最初から、三つ入っている。

| スキル | 中身 | 見えるエージェント |
|---|---|---|
| `api-recon` | 前端から API を洗い出す手順と、補助のスクリプト | `worker`、`auto`、`pentest` |
| `playwright-cli` | `playwright-cli` でブラウザを操作する手順 | なし |
| `scopesentry` | ScopeSentry の MCP の使い方 | なし |

上の「見えるエージェント」は、`GET /api/agents/{key}/visibility` で調べた結果である。`worker`、`auto`、`pentest` だけが `api-recon` を持ち、ほかのエージェントは何も持たない。

画面の上の四つの数はスキルの総数、呼ばれた回数の合計、一度も使われていないスキルの数、「Unmatched calls」である。最後の数は、エージェントが名前で呼んだのに、置き場にないスキルの数で、名前の誤りや、消してしまったスキルを見つける手がかりになる。

### エージェントがスキルを読む仕組み

エージェントには、`Skill` というツールが一つ渡される。説明には見えるスキルの名前と、`description` が一行ずつ並ぶ。長すぎる説明は切り詰められ、数が多いと名前だけになる。エージェントが `name` を指定して呼ぶと、そのスキルの `SKILL.md` の中身が返ってきて、エージェントがそれに従う。だから、`description` には、何をするスキルかと、いつ使うかの両方を書く。

### スキルを作る

「New skill」を押すと、「Basic info」と「Linked MCP」と「Visibility」の三つのタブがあるシートが開く。

| 欄 | 内容 |
|---|---|
| Name | 1〜64 文字。小文字の英字で始まり、小文字の英字、数字、ハイフンで書く。ハイフンで終わる名前や、ハイフンが二つ続く名前は使えない。中国語のような英字以外の文字も使える |
| Description | 何をして、いつ使うか。必須 |
| License、Compatibility | 任意。Compatibility には、`Requires sqlmap, python3` のように、必要なものを書く |
| Body | 手順の本文。空なら、骨組みを自動で作る |
| Linked MCP | このスキルが読み込まれたときに鍵が開く MCP サーバー |
| Visibility | 見えるエージェント |

zip で渡すこともできる。「Upload archive」に、`SKILL.md` を含む zip を選ぶ。同じ名前のスキルがあれば、上書きしてよいかを尋ねる。

API では `POST /api/skills` に、`name`、`description`、`instructions` を渡す。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/skills \
    -d '{"name":"lab-notes","description":"Notes on how to read the lab target. Use when asked about acme-shop.","instructions":"# Lab notes\n\nThe target answers plain GET and HEAD requests only."}'
{"name":"lab-notes"}
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/skills | jq -c '.skills[] | select(.name=="lab-notes")'
{"name":"lab-notes","description":"Notes on how to read the lab target. Use when asked about acme-shop.","files":["SKILL.md"],"calls":0,"tasks":0,"usage_agents":[]}
```

できた `SKILL.md` の先頭には、名前と説明が、YAML のフロントマターとして付く。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/skills/lab-notes/files/SKILL.md | jq -r .content
---
name: lab-notes
description: Notes on how to read the lab target. Use when asked about acme-shop.
---
# Lab notes

The target answers plain GET and HEAD requests only.
```

名前の誤りは保存の時点で断られる。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/skills -d '{"name":"Bad Name","description":"x"}'
{"error":"skill name must be 1-64 lowercase alphanumeric/hyphen characters, not starting/ending/doubling hyphens"}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/skills -d '{"name":"lab-empty","description":""}'
{"error":"description is required"}
```

スキルのファイルは ARTEX のコンテナの `/app/skills` に置かれる。新しく作った `lab-dir` というスキルが、同梱の三つと並んで、このディレクトリに現れた。データのディレクトリ（`/app/data`）の外にあるので、データだけをボリュームに割り当てている構成では、コンテナを消して作り直すと、画面で足したスキルも消える。残したいときは、`/app/skills` もボリュームにする。

## 知っておくこと

- ツール、MCP、スキルは、どれも、保存した後の新しいセッションから効く。進行中のセッションにはすぐには反映されない。
- stdio の MCP サーバーと、`command`、`script` のカスタムツールは ARTEX のサーバーと同じ権限で動く。自分で中身を確かめたものだけを入れる。
- MCP の環境変数とヘッダーは、画面にも API にも、値が見える形で残る。共有の環境では権限の小さい鍵だけを入れる。
- スキルの本文はエージェントに読まれる。手順書に書いた指示はそのまま、エージェントの行動を変える。

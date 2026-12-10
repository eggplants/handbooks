# Agents: プロンプトと道具を調整する

reporter のプロンプトの最後に、「Write the report in English.」という一行を足して、新しいタスクを走らせた。そのタスクで起きた reporter のセッションの LLM の記録には、足した一行が入っていた。足す前の reporter の記録には、入っていなかった。エージェントの設定は保存したあとの、次のセッションから効く。

サイドバーの「Agents」がその設定を置く画面である。

## 八つのエージェント

![Agents のページ。八つのカードが並び、それぞれに、名前、キー、Built-in か Custom のバッジ、説明、MCP と Skill と Tools の数が出ている](../images/screen-agents.png)

最初から入っているのは、八つである。バッジが「Built-in」なのは六つで、reporter と retester は「Custom」と出る。カードの下の `MCP 0`、`Skill 1`、`Tools 12` のような数はそのエージェントに結びつけた MCP サーバー、スキル、ツールの数である。

| キー | 画面の名前 | 役割 | ツール |
|---|---|---|---|
| `goals` | Goal Decomposition | 調査の目的を、独立して確かめられる小さな目標に分ける | 2 |
| `planner` | Planning | 状況を読んで目標を決め、本当に新しい方向があるときだけ、探索の意図を足す | 20 |
| `mainagent` | Main | 人との窓口。進み具合を見て、人の意図を、ヒントか優先度の高い意図に変える | 21 |
| `worker` | Execution | 意図を一つ受け取って実行し、見つけた事実と脆弱性を知識グラフへ書き戻して止まる | 12 |
| `auto` | Auto | プラットフォームの運用の補助。タスクと資産を操作し、スキル、カスタムツール、MCP の作成と変更もできる | 26 |
| `pentest` | Penetration Test | 偵察、攻撃面の発見、深い攻撃、検証、まとめまでを、一つのエージェントで通して行う | 6 |
| `reporter` | 보고서 작성 | 脆弱性が登録されると自動で起き、証拠と実行の過程を調べて、Markdown のレポートを書く | 12 |
| `retester` | Vulnerability Retest | 所見の詳細から、手で起動する。元の証拠を読み、独立した再テストの結論を保存する | 2 |

reporter だけは、画面の名前と説明が韓国語である。プロンプトはどのエージェントも中国語で書かれている。

## 設定のシート

カードを押すと、右からシートが開く。タブは、「Settings & prompt」、「Wrap-up prompt」、「MCP」、「Skill」、「Tools」の五つで、カスタムのエージェントには、「Triggers」が加わる。

![Execution の編集のシート。上に、Default model、Max turns、Run time、Web search、Interactive shell の欄があり、その下に、変数の一覧と、中国語のプロンプトが続く](../images/screen-agent-editor.png)

「Settings & prompt」の上半分が、実行の設定である。

| 欄 | 内容 |
|---|---|
| Default model (LLM config) | このエージェントに固定するプロファイル。「Save settings」を押してから効く。優先順位は、エージェントへの結びつけ、タスクやセッションの指定、全体で有効なプロファイルの順で、詳しくは[「LLM プロファイル: モデルごとの接続」](../llm/profiles.md)にある |
| Max turns | 一回の実行で回せる最大のターン数。0 は無制限 |
| Run time | 一回の実行の最大の秒数。0 は無制限 |
| Web search | 先に「System settings」で、検索のバックエンドを有効にしないと、オンにできない |
| Interactive shell | オンにすると、`shell_open`、`shell_send`、`shell_read`、`shell_close`、`shell_list` の五つで、msfconsole、ssh、REPL のような対話のプログラムを、持続する PTY の上で動かせる |

最初の値は八つとも、Max turns が 0 で、Web search がオフである。Run time は、`pentest` だけが 0（無制限）で、ほかは 1200 秒である。Interactive shell は、`planner`、`mainagent`、`worker`、`auto`、`pentest` でオン、`goals`、`reporter`、`retester` でオフになっている。

## プロンプトを書き換える

シートの下半分がプロンプトの本文である。本文の上に、使える変数が並ぶ。クリックすると、その場所に差し込まれる。変数は実行のときに、ARTEX が実際の値に置き換える。`worker` では、次の四つが使える（このうち `WorkerName` は、ソースを読むと、ARTEX が値を入れず、空になる）。

```text
{{.ProxyAddr}}  {{.WorkerName}}  {{.Now}}  {{.DataDir}}
```

「Preview render」を押すと、変数に例の値を入れた結果が見える。「Save as new version」で保存すると、新しいバージョンができ、「Version history」に並ぶ。履歴からは「Compare with current version」で現在のバージョンと比べ、「Load into editor」でエディターへ戻せる。

API では `PUT /api/agents/{key}/prompt` に、`Template` と `Note` を渡す。応答はできたバージョンの番号である。

```console
$ P=$(curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/agents/reporter | jq -r .prompt)
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/agents/reporter/prompt \
    -d "$(jq -n --arg t "$P"$'\n\n''Write the report in English.' '{Template:$t, Note:"doc test: English report"}')"
{"version":2}
```

足した一行が効いたかは、次のセッションの LLM の記録で確かめた。タスクを走らせると、reporter は、`conv-31` のようなセッションで動く。その記録の本文に、一行が入っているかを数える。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/llm/records/223 \
    | jq -r '[.. | strings] | map(select(test("Write the report in English"))) | length'
2
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/llm/records/212 \
    | jq -r '[.. | strings] | map(select(test("Write the report in English"))) | length'
0
```

223 番は、書き換えたあとの reporter のセッションで、一行は、記録の二つの文字列に入っていたので、数は 2 になった。212 番は書き換える前のセッションで、数は 0 だった。

「Restore default」は、組み込みの既定の文を持つエージェントでしか使えない。reporter はカスタムのエージェントなので、API が「This agent has no built-in default prompt, so it cannot be restored」と断った。元に戻すには、履歴の最初のバージョン（メモは「内置默认」）を「Load into editor」で呼び出し、新しいバージョンとして保存し直す。バージョンは、積み上がっていくだけで、消えない。

reporter の既定のプロンプトは、中国語で、「全程中文」（すべて中国語で）と、レポートの言語を指定している。ただし、レポートの言語は System settings の出力の言語（`output_language`）で決まる。ARTEX がプロンプトの末尾に、本文では上書きできない言語の指示を足すからである（ソースのコメントによる）。プロンプトを書き換えても、この指示が優先されるはずだが、本物のモデルがどうするかは、スタブでは確かめていない。

## ラップアップのプロンプト

「Wrap-up prompt」のタブには、エージェントが時間切れや、ターンの使い切りで終わるときに、システムが差し込む文を置く。差し込んだあと、最後の回が走る。まず、見つけたのに、まだ保存していないものを書き戻し、次に、一文の要約を出す、というのが、既定の動きである。「Wrap-up rounds」で、この最後の回の数を変えられる。0 なら、組み込みの既定の回数になる。

タスクの全体が時間切れで終わるときのための文も、別に持っている（「Task timeout wrap-up」。持つのは `worker` と `planner` だけである）。画面の説明によると、こちらは、ターンごとの文と、狙いが逆になることがある。たとえば、プランナーはターンごとの文では「止まらずに計画を続けよ」と言われるが、タスクの時間切れでは「時間どおりに止まり、最終の判断をせよ」と言われる。

## MCP、Skill、Tools のタブ

三つのタブはそのエージェントに、どれを見せるかを選ぶ。

- 「MCP」: 見せる MCP サーバー。
- 「Skill」: 見せるスキル。
- 「Tools」: 結びつける組み込みのツール。ツールの名前と、中国語の説明が並び、チェックを入れたものだけが、そのエージェントに渡る（基本の道具の `Read`、`Write`、`Edit`、`MultiEdit`、`LS`、`Glob`、`Grep`、`Bash` は、チェックにかかわらず、いつも渡る）。「Traffic」のバッジが付いたツールは、通信の記録がオンでないと使えない（「Traffic capture must be enabled」）。

それぞれの中身は [「Skills、MCP、Tools: 道具を足す」](skills-mcp-tools.md)で説明する。

## トリガーでエージェントを起こす

カスタムのエージェントは条件を満たすと、ひとりで起きる。「Triggers」のタブで、その条件を決める。条件が満たされるたびに、新しいセッションが一つできて、走る。

![reporter の Triggers のタブ。上に、Run mode と Merge mode と Max concurrent runs の欄、その下に、六つの条件のチェックと Add trigger のボタンがあり、下の Existing triggers に Tool call の一件が出ている](../images/screen-agent-triggers.png)

起動の条件は六つある。

| 条件 | 起きるとき |
|---|---|
| Scheduled trigger | 決めた間隔（秒）が来るたび |
| Trigger on vulnerability found | 脆弱性が見つかったとき |
| Trigger on goal met | 目標が達成されたとき |
| Trigger on task timeout | タスクが時間切れになったとき |
| Trigger on tool call | 選んだツールが、呼び出しを終えるたび（一つ以上を選ぶ） |
| Trigger on task creation | タスクが作られたとき |

条件ごとに、エージェントへ送るメッセージを書く。システムはそのメッセージのあとに、関係するタスクや脆弱性、目標、ツールの引数と戻り値を付け足す。

「Post-trigger handling policy」で、同時に起きたときの扱いを決める。「Run mode」は、`Serial`（順に一つずつ）か `Parallel`（セッションごとに並列）で、`Serial` のときは、「Merge mode」を、`Merge by task`（同じタスクの起動を一つにまとめる）、`Merge all into one`（待っている起動をすべて一つにまとめる）、`No merging`（まとめない）から選ぶ。`Parallel` では、「Max concurrent runs」が上限で、超えた分は、空きを待つ。

reporter が持つトリガーは、一つである。ツールの呼び出しで起き、見るツールは `report_finding` だけで、`Parallel`、並列は 5、まとめない設定になっている。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/agents/reporter/triggers \
    | jq -c '.triggers[0] | del(.tool_call_message) | del(.interval_message,.finding_message,.goal_message,.task_timeout_message)'
{"id":1,"agent_key":"reporter","enabled":true,"interval_sec":0,"on_finding":false,"on_goal_met":false,"on_task_timeout":false,"on_tool_call":true,"on_task_create":false,"task_create_message":"","tool_names":["report_finding"]}
```

メッセージ（`tool_call_message`）は、省いてある。中国語で、「いま `report_finding` が一つ登録された。戻りの JSON の `finding_id` と `finding_node_id` を読み、証拠を調べて、レポートを `update_finding_report` で保存せよ」という内容が、手順つきで書かれている。レポートを自動で書かせたくないときは、このトリガーのトグルをオフにする。

## エージェントを足す

「New agent」を押すと、カスタムのエージェントを作れる。キー、名前、説明を入れる。キーは内部の識別子で、あとから変えられない。小文字で始めて、小文字、数字、アンダースコアだけで書く。API では `POST /api/agents` である。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/agents \
    -d '{"key":"lab_helper","name":"Lab helper","description":"Answers questions about the lab target."}'
{"id":"9","key":"lab_helper","name":"Lab helper","description":"Answers questions about the lab target.","role":"assistant","builtin":false,"enabled":true,"max_turns":0,"run_seconds":1200,"web_search":false,"interactive_shell":false,"llm_profile_id":null,"trigger_run_mode":"serial","trigger_merge_mode":"all","trigger_max_parallel":5,"mcp_count":0,"skill_count":0,"tool_count":0}
```

作ったばかりのエージェントも基本の道具（`Read`、`Write`、`Edit`、`MultiEdit`、`LS`、`Glob`、`Grep`、`Bash`）はいつも持つ。「Tools」のタブで結びつけるのは、ARTEX 自身の道具（`add_intent`、`report_finding` など）だけで、基本の道具はこのタブでは外せない。不正なキーは `key must start with a lowercase letter and may contain only lowercase letters, digits, and underscores` で断られる。

## 知っておくこと

- プロンプトの書き換えは保存したあとの、新しいセッションから効く。
- 組み込みのエージェントのプロンプトは、中国語である。書き換えるときは、モデルが読める言語で書く。
- 「Run time」を 0 にした `pentest` は時間で止まらない。会話の側で動くので、タスクの一時停止では止まらない。止めるには、会話の側で止めるか、タイムアウトを別に決める。

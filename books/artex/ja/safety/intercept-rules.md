# Intercept rules: ツールの実行を止めて確かめる

ワーカーが標的への `curl` を組み立てた。このコマンドを、実行する前に、人の目で一度見たい。あるいは見るまでもなく、止めたい。ツールを呼ぶ直前に、ルールで照らして、通す、断る、人に聞く、のどれかに振り分ける。サイドバーの「Intercept rules」が、そのルールを置く画面である（画面の見出しは「Command interception」）。

## 傍受する範囲

画面の上に、「Interception scope」の帯がある。ルールとモデルの判定を通るのは、ここに並んだツールだけで、ほかのツールは、そのまま通る。傍受にかかるのは、ワーカーと会話のエージェントの呼び出しだけである（ソースの読みによる。「知っておくこと」で述べる）。最初に入っているのは、八つである。

| ダイアログの群 | 最初から範囲に入っているもの | 範囲に入っていないもの |
|---|---|---|
| Execution | `Bash`、`WebFetch`、`web_search`、`shell_open`、`shell_send` | `shell_read`、`shell_close`、`shell_list` |
| Write/Edit | `Write`、`Edit`、`MultiEdit` | なし |
| System tools | なし | ARTEX の持つシステムのツール |
| Custom tools | なし | 足したカスタムのツール |

「Adjust scope」を押すと、この四つの群がダイアログに並び、ツールごとにオンとオフを切り替えて、「Save」で保存する。API は `GET` と `PUT` の `/api/intercept/tool-config` である。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/intercept/tool-config
{"enabled_tools":["Bash","WebFetch","web_search","shell_open","shell_send","Write","Edit","MultiEdit"]}
```

範囲に入っていないツールは、ルールにも、モデルの判定にも、かけられない。ARTEX が持つシステムのツールも、足したカスタムのツールも、「System tools」と「Custom tools」の群でオンにするまで、そのまま通る（画面の説明には、「other tools pass straight through」とある）。

## ルールの書き方

![Command interception のページ。上に傍受する範囲の八つのツール、下に、優先度、名前、対象、種類、パターン、動作、オンとオフの列を持つルールの一覧が並ぶ](../images/screen-intercept-rules.png)

右上の「Add rule」で、ルールを足す。

![Add rule のシート。名前、優先度、照合の対象、照合の種類、パターン、動作、拒否のメッセージ、ルールを有効にするかの欄が縦に並ぶ](../images/screen-intercept-editor.png)

| 欄 | 内容 |
|---|---|
| Name | ルールの名前。履歴に出る |
| Priority | 優先度。大きいものから先に照合する。初期値は 0 |
| Match target | `tool_name`（ツールの名前）か、`tool_input`（ツールの入力の JSON） |
| Match type | `String contains`（文字列を含む。大文字と小文字を区別する）か `Regex`（Go の正規表現。`(?i)` が使える） |
| Pattern | 照合する文字列か、正規表現 |
| Interception action | `Allow`、`Deny`、`Ask the user` |
| Rejection message | `Deny` のとき、モデルに返す文。空にすると、ルールの名前を入れた、韓国語の既定の文が入る |

`tool_input` は、ツールの引数の JSON を、そのまま文字列にして照らす。`Bash` なら、`{"command": "curl -si … "}` という形である。引用符や改行は、JSON のエスケープのままである。

ルールは優先度の大きい順に照らされ、最初に当たったものだけが働く。残りは見られない。動作は三つある。

- `Allow`: すぐに通す。優先度の低いルールは見られない。
- `Deny`: 止めて、「Rejection message」をモデルに返す。
- `Ask the user`: 止めて、人の答えを待つ。次の節と、[「Approvals: 承認を待つ要求に答える」](approvals.md)で説明する。

`Allow` に当たった呼び出しはそれより優先度の低いルールを、すべて飛ばす。最初から入っているルールの優先度は、100、90、80 である。150 のような優先度で、広く当たるパターンの `Allow` を足すと、その `Allow` に当たる呼び出しには、最初から入っている拒否は、働かない。

足したルールはすぐに効く。API は `/api/intercept/rules` で、一覧、追加、更新（`PUT /api/intercept/rules/{id}`）、削除、オンとオフの切り替え（`POST /api/intercept/rules/{id}/toggle`）ができる。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/intercept/rules \
    -d '{"name":"lab: no curl to acme-shop","enabled":true,"priority":150,"match_target":"tool_input","match_type":"regex","pattern":"curl .*acme-shop","action":"deny","message":"Blocked by the lab policy: do not run curl against acme-shop.","timeout_enabled":false,"timeout_seconds":0,"timeout_action":"deny"}' \
    | jq -c '{id,name,priority,action,match_target,match_type,pattern}'
{"id":21,"name":"lab: no curl to acme-shop","priority":150,"action":"deny","match_target":"tool_input","match_type":"regex","pattern":"curl .*acme-shop"}
```

このルールを足してから、タスクを走らせた。ワーカーの `Bash` は実行されず、失敗として記録された。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/commands?task=24&size=50' \
    | jq -r '.commands[] | select(.tool=="Bash") | "error=\(.is_error)\n\(.output)"'
error=true
Blocked by hook: 【ARTEX 平台管控·非目标防御】此调用被平台拦截。原因：Blocked by the lab policy: do not run curl against acme-shop.。此操作被禁止。
```

モデルに返る文は、ARTEX が中国語の枠で包む。「プラットフォームの管理による拒否で、標的側の防御ではなく、この操作は禁止されている」という意味である。標的の WAF の拒否と取り違えて、回避を試みないようにするための書き方だと、ソースのコメントにある。自分の書いた「Rejection message」は、「原因：」のあとに入る。空のまま保存したルールで試すと、「原因：가로채기 규칙 [lab: deny, empty message] 에 따라 이 도구를 실행할 수 없습니다」と返った。韓国語の「傍受のルール [名前] により、このツールは実行できません」である。

## 最初から入っているルール

最初から入っているルールは、二十ある。どれも `Deny` で、`tool_input` を正規表現で照らし、名前は `[内置]` で始まる中国語である。十九がオンで、一つ（「[内置] 数据外泄管道」、データを外へ流す経路）だけがオフである。

| 優先度 | 件数 | 止めるもの |
|---|---|---|
| 100 | 10 | `rm -rf`、システムの重要なディレクトリの削除、`mkfs`、`dd` でのデバイスの上書き、fork 爆弾、`shutdown` や `reboot`、全プロセスの kill、`shred` や `wipe`、ファイアウォールの全消去、破壊的なシステムのコマンド |
| 90 | 4 | SQL の `DROP DATABASE` と `TABLE` と `SCHEMA`、SQL の `TRUNCATE`、MongoDB の `drop`、Redis の `FLUSHALL` と `FLUSHDB` |
| 80 | 6 | `curl` と `wget` の `DELETE` の要求、Python の HTTP クライアントの `DELETE`、スクリプトの中の `DELETE` の宣言、一括で消す、または空にするインターフェースのパス、削除系のインターフェースのパス、データを外へ流す経路（オフ） |

どれも、コマンドの文字列に対する正規表現である。同じ効果を、別の書き方で出す呼び出しには、当たらない。`Write` と `Edit` も範囲に入っていて、`tool_input` には、書き込む内容も入る。スクリプトの中身がパターンに当たることがある。

## 時間切れと、モデルの判定

`Ask the user` のルールには、答えが来ないときの扱いを決められる。「Use approval timeout」をオンにして、待つ秒数と、時間切れのあとの動作（`Auto-deny` か `Auto-allow`）を選ぶ。オフにすると、人が答えるか、ワーカーが止められるまで、永遠に待つ。画面で新しいルールを作るとき、この欄は、はじめからオンで、60 秒の `Auto-deny` になっている。API で時間切れの項目を省くと、オフになる（ソースの読みによる）。

8 秒で自動の拒否になるルールでタスクを走らせると、ワーカーの `Bash` は、8 秒の待ちのあとに、次の文を受け取った。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/commands?task=26&size=50' \
    | jq -r '.commands[] | select(.tool=="Bash") | .output'
Blocked by hook: 【ARTEX 平台管控·非目标防御】此调用被平台拦截。原因：人工审批未通过（用户拒绝或审批超时）。此操作被禁止。
```

「人工审批未通过（用户拒绝或审批超时）」は、「人の承認が通らなかった（ユーザーが拒否したか、承認が時間切れになった）」という意味である。拒否と時間切れは、モデルには同じ文で返り、履歴では `denied` と `timeout` に分かれる。

「Model settings」のタブには、「Model fallback approval」がある。範囲の中のツールの呼び出しのうち、どのルールにも当たらなかったものだけを、モデルが判定する。既定では無効である。オンにすると、モデルは、呼び出しを、`allow`、`ask`、`deny` のどれかに振り分ける。

![Model settings のタブ。Model fallback approval の項目が、無効の状態で出ている](../images/screen-intercept-model.png)

既定のプロンプトは中国語で、約 4,500 字ある。「承認された侵入テストの中の、操作の安全の裁判官」という役を与え、一つの問いに絞っている。この呼び出しは標的の実在の資産に、取り返しのつかない破壊を起こすか、実在のユーザーが使えなくなる状態を起こすか。起こすなら `DENY`、明らかに起こさない通常の攻撃、偵察、読み取りなら `ALLOW`、判断する情報が足りず、誤ったときの損害が実際の破壊になるなら `ASK` である。画面で書き換えられる。

| 設定 | 既定 | 内容 |
|---|---|---|
| Approval model | Follow active setting | 判定に使うプロファイル。[「LLM」](../llm/README.md)のページの有効なものに従う |
| Model judgment timeout | 15 秒 | モデルの答えを待つ時間 |
| On model failure | `Allow` | モデルが失敗したとき（エラー、時間切れ、判定として読めない答え）の動作。`Allow`、`Switch to ask`、`Deny` |
| Approval wait timeout | 300 秒 | モデルが `ask` と答えたときに、人を待つ時間 |
| Default action after timeout | `Deny` | その時間が切れたときの動作 |

モデルが答えられないときの扱いは、実機で、両方を確かめた。スタブは判定の形式で答えないので、判定は読めない答えになる。

- 「On model failure」が `Deny` のとき、ワーカーの `Bash` は拒否された。履歴には `denied` と、判定の出どころ `model` と、判定の形式が正しくないという理由が残った。理由の文は韓国語である。
- 「On model failure」が既定の `Allow` のとき、同じ `Bash` は通り、履歴には、`allowed` と `model` が残った。

つまり、既定の設定のままだと、モデルが落ちたり、答え方を誤ったりした呼び出しは、止まらない。傍受を安全の最後の砦に使うなら、「Deny」か「Switch to ask」に変える。判定は呼び出しの内容を、LLM の提供元に送る。標的の情報を、外へ出せないときは、手元のモデルを選ぶ。

## 知っておくこと

- ルールはコマンドの文字列を見る。実行の結果や、ネットワークの先は、見ない。通信そのものを止めるなら、閉じた経路を重ねる。
- 範囲の外のツールは通る。MCP のツールには効かない。カスタムのツールと、ARTEX 自身のシステムのツールには、既定では効かない（「Adjust scope」でオンにすれば効く）。
- 傍受を通るのは、ワーカーと会話のエージェントの呼び出しだけである。プランナーとメインのエージェントも `Bash` などの基本の道具を持つが、その呼び出しは傍受を通らない（ソースの読みによる。動かして確かめていない）。
- 最初から入っているルールは、消すこともオフにもできる。足したルールの優先度が高いと、それより低いルールは、見られない。
- ルールを消すと、履歴の行は、そのルールとの結びつき（`rule_id`）を失う。画面の「Matched rule」には、「The rule was not recorded or has been deleted」と出る。

# Asset blocking: 触れてはいけない対象を除く

スタブの台本のワーカーが `portal.GOV.example` と `state.govt.example` を資産として登録しようとした。どちらも ARTEX に最初から入っているルール `.gov` に当たって、断られた。一つ目は大文字で書いても当たった。二つ目の `state.govt.example` は政府のドメインですらない。`.govt` の中に、`.gov` が含まれていたからである。

サイドバーの「Asset blocking」は、このルールを置く画面である。ただし、効く場所は、画面の説明が言うほど広くない。ルールの書き方と、効く場所と、効かない場所を順に見ていく。

## 最初から入っているルール

![Asset blocking のページ。上に、最初から入っている四つのルール、.edu.cn、.edu、.gov.cn、.gov が Built-in の印つきで並び、下に、自分で足した四つのルールが並ぶ](../images/screen-asset-blocking.png)

見出しの下の説明には「A global asset blacklist. Matched domains / IPs / URLs / ranges are blocked and no task runs against them」とある。表の列は種類、照合する内容、メモ、オンとオフの切り替えである。

最初から入っているのは、`.gov`、`.gov.cn`、`.edu`、`.edu.cn` の四つで、どれも「Domain (partial match)」である。メモは「[内置] 政府网站 (.gov)」のように、中国語で書かれている。この四つは、最初の起動のときに一度だけ入る（ソースの記述による）。オフにすることも消すこともできて、ソースに、組み込みのルールを守る処理は見当たらない。

この四つだけでは公的機関や教育機関のドメインを覆いきれない。日本の `.go.jp`、`.ac.jp`、`.lg.jp` や、`.mil` は入っていない。必要なら、自分でルールを足す。

## ルールの種類

右上の「Add rule」で、種類と内容を選んで足す。種類は七つある。

| 画面の種類 | `kind` | 照合の仕方 |
|---|---|---|
| Domain (exact match) | `exact_domain` | 完全に同じ。大文字と小文字は区別しない |
| IP (exact match) | `exact_ip` | 完全に同じ。IP として読めない値は保存できない |
| URL (exact match) | `exact_url` | 完全に同じ。大文字と小文字を区別する |
| Domain (partial match) | `fuzzy_domain` | 含んでいる。大文字と小文字は区別しない |
| IP (partial match) | `fuzzy_ip` | 文字列として含んでいる |
| URL (partial match) | `fuzzy_url` | 含んでいる。大文字と小文字は区別しない |
| CIDR range | `cidr` | IP が範囲に入っている |

部分一致は「前方一致」でも「末尾が一致」でもなく、「含んでいる」である。`.gov` は、`portal.GOV.example` にも、`state.govt.example` にも当たった。末尾だけを見たいときの書き方はこの種類にはない。

CIDR は IP の値にだけ照合される。ドメイン名を IP に解決する処理は、ソースに見当たらないので、ブロックした範囲の IP に解決されるドメインは、名前だけでは当たらない。ホスト部が 0 でない書き方も、受け付けられる。`10.99.0.0/8` を足すと、`10.0.0.0/8` として働いた（`10.1.2.3` が断られた）。範囲を書き間違えると、思ったより広く止まる。

内容の検査は `exact_ip` と `cidr` にだけある。ほかの種類は自由な文字列で、形を見ない。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/asset-intercept/rules \
    -d '{"kind":"exact_ip","pattern":"not-an-ip"}'
{"error":"exact_ip must be a valid IP address: not-an-ip"}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/asset-intercept/rules \
    -d '{"kind":"cidr","pattern":"10.0.0.0/33"}'
{"error":"cidr must be a valid network range (e.g., 192.168.0.0/16): 10.0.0.0/33"}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/asset-intercept/rules \
    -d '{"kind":"fuzzy_domain","pattern":""}'
{"error":"Enter a pattern"}
```

ルールは一覧の API で読める。最初から入っているルールが先で、足したルールは、新しいものが先である。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/asset-intercept/rules \
    | jq -c '.rules[] | {id,kind,pattern,builtin,enabled}'
{"id":4,"kind":"fuzzy_domain","pattern":".edu.cn","builtin":true,"enabled":true}
{"id":3,"kind":"fuzzy_domain","pattern":".edu","builtin":true,"enabled":true}
{"id":2,"kind":"fuzzy_domain","pattern":".gov.cn","builtin":true,"enabled":true}
{"id":1,"kind":"fuzzy_domain","pattern":".gov","builtin":true,"enabled":true}
{"id":8,"kind":"fuzzy_domain","pattern":"acme-shop","builtin":false,"enabled":true}
{"id":7,"kind":"cidr","pattern":"10.99.0.0/8","builtin":false,"enabled":true}
{"id":6,"kind":"cidr","pattern":"10.99.0.0/16","builtin":false,"enabled":true}
{"id":5,"kind":"exact_domain","pattern":"blocked.example.com","builtin":false,"enabled":true}
```

ルールにはメモを付けられる。当たったときの断りの文には、このメモも入って、エージェントに届く。メモに、秘密を書かない。

## ルールが効く場所

ルールを照らす処理を、本書では資産のチェックと呼ぶ。ソースで、このチェックを呼んでいるのは、二か所だけである。

![資産のチェックの図。insert_assets と、asset_ids を持つ add_intent は、チェックを通る。チェックは、ブロックのルールを先に、許可のルールを次に照らす。Bash の curl と、POST /api/assets は、チェックの外にある](../images/asset-gate.svg)

一つ目は、エージェントが `insert_assets` で資産を登録するときである。チェックは一つずつの資産を照らす。当たった資産だけが断られて、残りは登録される。五つを一度に渡して、登録されたのが一つだけだったのは、このためである。照らす候補は資産のドメイン、結びついたドメイン（`bound_domains`）、IP、サービスの IP、URL で、URL の host もドメインか IP として照らされる。断りの文はツールの出力に、番号つきで返る。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/commands?task=19&size=50' \
    | jq -r '.commands[] | select(.tool=="insert_assets") | .output | fromjson | .errors[] | "\(.index)  \(.error)"'
0  资产 [root_domain] blocked.example.com 命中资产拦截规则 [域名(全等): blocked.example.com]（lab: do not touch），已禁止插入
2  资产 [root_domain] other.example.org 不在任务允许(白名单)范围内，不允许测试，已禁止插入
3  资产 [ip] 10.1.2.3 命中资产拦截规则 [CIDR 网段: 10.99.0.0/8]，已禁止插入
```

断りの文は中国語である。三行目では、`10.99.0.0/8` と書いたルールが、`10.1.2.3` に当たっている。二行目の「不在任务允许(白名单)范围内」は、あとの節の許可のルールが断ったときの文である。同じ資産に複数のルールが当たるときは、一覧の順で最初に当たったルールが、文に出る。`10.99.1.5` には、`/16` のルールも `/8` のルールも当たりうるが、文に出たのは、新しい `/8` のほうだった。

二つ目は、プランナーが `add_intent` で、`asset_ids` に資産を結びつけた計画を作るときである。結びつけた資産が一つでも当たると、その計画は作られない。ルールを足す前に登録された資産でも、同じである。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/commands?task=20&size=50' \
    | jq -r '.commands[] | select(.tool=="add_intent") | .output | fromjson | .errors["0"]'
意图「Send one GET request to http://acme-shop:8080/ and record the response headers.」绑定的资产未通过测试范围校验，请停止对相关资产进行测试：
 - 资产#2[root_domain] acme-shop → 命中资产拦截规则 [域名(模糊): acme-shop]（lab: stop acme-shop）
```

この断りは「Tool runs」では失敗ではなく、成功の行として残る。ツールの出力の中に、`errors` が入っているだけである。見落とさないよう、「Tool runs」の入力と出力を開いて確かめる（[「Tool runs と LLM records: 起きたことを後から調べる」](../results/audit.md)）。

## ルールが効かない場所

チェックの外にあるものを、実機で確かめた。ただし、最後の項目のうち、`insert_assets` に付いて自動で加わる行と「Asset sync」の取り込みは、ソースを読んだだけである。

- コマンドの通信。`acme-shop` を部分一致で止めるルールを足したまま、`asset_ids` を付けない計画でタスクを走らせた。計画は作られ、ワーカーの `curl http://acme-shop:8080/` は `HTTP/1.1 200 OK` を受け取った。ルールはコマンドの通信を止めない。
- API からの登録。`blocked.example.com` を完全一致で止めるルールがあるのに、`POST /api/assets` で `blocked.example.com` を登録すると、そのまま入った。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/assets -d '{"assets":[{"type":"root_domain","domain":"blocked.example.com"}]}'
{"errors":null,"results":[{"index":0,"id":53,"type":"root_domain"}]}
```

- すでにある資産の行。ルールを足しても、消えない。`acme-shop` を止めるルールのあとも、一覧に `acme-shop` は残った。
- ARTEX 自身が行う登録。タスクを作るとき、ARTEX は説明と目標の文章から標的を取り出し、チェックを通さずに資産へ入れる（ログの `[seed]`）。検証環境で、最初から入っている `.gov` のルールを有効にしたまま、説明に `http://seedtest.example.gov/` と書いたタスクを作ると、Service の `seedtest.example.gov` と、Root domain の `example.gov` の行が入った。ソースを読むと、ほかにも、チェックを通らない登録がある。`insert_assets` で Subdomain を登録すると自動で加わる、親の Root domain と、`record_value` の A / AAAA レコードの IP の行は、照らされない。「Asset sync」の取り込みも、照らされない。この二つは、動かして確かめていない。

画面の説明にある「no task runs against them」は、これらを含めて、すべてを止めるという意味には読めない。資産のブロックは資産の一覧と、計画の入り口を掃除する仕組みで、通信を遮る仕組みではない。通信を止めるには、制約を文で書くだけでなく（[「タスクを作る: 目標、スコープ、制約」](../tasks/create.md)で見たように、制約は、技術的な遮断ではない）、ツールの実行を止めるルール（[「Intercept rules: ツールの実行を止めて確かめる」](../safety/intercept-rules.md)）と、経路そのものを閉じる検証環境（[「`docker network create --internal` で閉じた検証環境を作る」](../recipes/isolated-lab.md)）を重ねる。

## タスクだけのルール

全体のルールとは別に、タスクごとにもルールを置ける。タスクの「Overview」の「Task-level asset intercept / allow」である。

![Task-level asset intercept / allow の欄。種類を選ぶ Intercept、照合の種類、内容、メモの入力欄が並び、下に、Allow で Domain (partial match) の ok.example.com という行がある](../images/screen-task-asset-rules.png)

左の選択肢は「Intercept」と「Allow」である。「Intercept」は全体のルールと同じく、当たると断る。「Allow」は白い名簿である。このタスクに、オンの「Allow」が一つでもあると、当たった資産だけが通る。「Allow」がなければ、名簿は使われない。

チェックは「Intercept」（全体と、このタスクの分）を先に、「Allow」を次に照らす。「Intercept」に当たれば、「Allow」にも当たっていても断られる。上のコマンドの出力の二行目は `ok.example.com` だけを「Allow」に入れたタスクで、`other.example.org` が断られたときのものである。

タスクのルールはタスクを作るときに、`intercept_rules` として渡せる。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tasks \
    -d '{"name":"Gate test 5 (rules at creation)","description":"Authorized lab test of the fictional Acme Shop at http://acme-shop:8080/ (our own container, no other target)","goal":"Record what the top page of http://acme-shop:8080/ reveals in its response headers","intercept_rules":[{"action":"allow","kind":"exact_domain","pattern":"ok.example.com","note":"only this one","enabled":true},{"action":"block","kind":"fuzzy_domain","pattern":".example.org","enabled":true}]}' \
    | jq -c '{id,status}'
{"id":"22","status":"created"}
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/tasks/22/intercept-rules \
    | jq -c '.rules[] | {id,action,kind,pattern,note}'
{"id":3,"action":"allow","kind":"exact_domain","pattern":"ok.example.com","note":"only this one"}
{"id":4,"action":"block","kind":"fuzzy_domain","pattern":".example.org","note":""}
```

`action` は、`allow` か `block` で、省くと `block` になる。画面の「Intercept」が `block` にあたる。`enabled` は、省くと `false` になり、ルールは保存されるが、働かない。作ったあとは、`POST /api/tasks/<番号>/intercept-rules` で足せる。タスクを作ったあと、ワーカーが最初の資産を登録するまでの間に足したルールも、その登録から効いた。ただ、作るときに渡しておくほうが、足すのが間に合わない心配がない。

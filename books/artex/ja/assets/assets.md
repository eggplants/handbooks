# Assets: 見つかった対象を一覧する

検証の途中で、`acme-shop` の行に結びついたタスクの番号を API で見ると、十六の番号が並んでいた。タスクは何度も作り直したのに、資産の行は一つのままである。資産はタスクごとの持ち物ではなく、ARTEX 全体で共有する一覧に入る。サイドバーの「Assets」はその一覧である。

## 七つのタブ

見出しの下に、種類ごとのタブが並ぶ。タブの右の数字は、その種類の件数で、見出しの右には、全体の件数（「7 total」のような表示）が出る。「Refresh」で読み直す。

| タブ | 主な列 |
|---|---|
| Company | Company、Asset count、Asset scope |
| Root domain | Domain、ICP registration、Owning company |
| IP | IP、C segment、Bound domains、Open ports |
| Subdomain | Domain、Root domain、Record type、Record value |
| Application | Application name、Bundle ID、Category、ICP registration |
| Service | Service、Domain、IP、Port、Status code、Title、Fingerprint、Auth |
| Endpoint | Method、Full URL、Parameters |

Company 以外のタブの行には、左にチェックボックス、右にごみ箱のアイコンがある。並ぶのは、ワーカーが `insert_assets` で登録した資産と、API で入れた資産に加えて、ARTEX が自分で入れる行である。タスクを作るときの標的と、登録した資産に付いて自動で加わる親のドメインや IP の行がそれにあたる。「Asset sync」で取り込んだ資産も、ソースの上では並ぶが、動かして確かめていない（[「二つのグラフ: 探索の記録と資産の地図」](../how/graphs.md)）。同じ資産を別のタスクが見つけると、行は増えず、API の `task_ids` に、そのタスクの番号が加わる。

## 式で絞り込む

Company 以外のタブには、検索欄がある。いま開いているタブの種類の中だけを、式で絞り込む。

![Assets の Root domain タブ。検索欄に domain=example と入れると、三件が出て、Owning company の列に Acme Corp、Example Inc、Unassigned が並ぶ](../images/screen-assets-search.png)

式は `欄の名前` と `演算子` と `値` を並べ、`AND`、`OR`、括弧でつなぐ。値だけを書くと、全文の検索になる。

| 書き方 | 意味 | 例 |
|---|---|---|
| `欄=値` | 部分一致 | `domain=example` |
| `欄==値` | 完全一致 | `domain==example.com` |
| `欄!=値` | 除く | `domain!=blocked.example.com` |
| `>`、`>=`、`<`、`<=` | 数値の比較（`port`、`status_code`） | `port>=8000` |
| `AND`、`OR`、`( )` | 組み合わせ | `(port==8080 OR port==443) AND domain=acme` |
| 値だけ | 全文の検索 | `acme` |

使える欄は `domain`、`ip`、`url`、`root_domain`、`page_title`（`title` でもよい）、`icp`、`service_name`、`app_name`、`bundle_id`、`category`、`app_icp`、`method`、`service_type`（`http` か `other`）、`record_type`、`technology`（`tech` でもよい）、`port`、`status_code`、`company_id`、`task_id` である。API では `GET /api/assets` に、`type`（`root_domain`、`ip`、`subdomain`、`app`、`service`、`endpoint`）と `dsl` を渡す。

```console
$ curl -s -G -H "Authorization: Bearer $TOKEN" \
    --data-urlencode 'type=root_domain' --data-urlencode 'dsl=domain=example AND domain!=blocked.example.com' \
    http://127.0.0.1:8787/api/assets | jq -c '[.total, (.assets | map(.domain))]'
[2,["example.com","ok.example.com"]]
```

次の三つは、書いたあとで気づきにくい。

- 知らない欄の名前を書いても、エラーにならない。`名前=値` が、ふつうの文字列として探される。たとえば `id=1` は URL に `?id=1` を含む行に当たる。当たる行がなければ、0 件になる。
- 数値の欄に数でない値を書くと、`字段 port 需要整数值: abc` のように、中国語のエラーが返る。
- `ip=198.51.100` のような部分一致は Subdomain の行にも効く。行に、名前を解決した IP が入っているためである。

## 会社と範囲

資産を、持ち主ごとにまとめたいときは、会社を作る。「Company」のタブの右上、「Add company」を押す。

![Add company のダイアログ。会社の名前と、一行に一つずつ書く範囲を入れると、下に、検出した種類が Domain 1、IP 1、CIDR 1、Keyword 1 と出て、不正な行が赤で示される](../images/screen-company-dialog.png)

「Asset scope」には一行に一つずつ、その会社が持つ範囲を書く。種類は書いた文字列から自動で決まる。

| 種類 | 例 | 資産との結びつき |
|---|---|---|
| Domain | `example.com` | 同じ名前の Root domain と、配下の Subdomain が会社に結びつく |
| IP | `203.0.113.10` | その IP の資産が結びつく |
| CIDR | `198.51.100.0/24` | 範囲に入る IP の資産が結びつく。IPv4 は `/16` から `/32` まで、IPv6 は `/32` から `/128` まで（画面の検査による） |
| ICP | 登録番号 | 登録番号が同じ資産が結びつく（画面の説明による） |
| Keyword | 会社名など | 資産には結びつけない。エージェントへの手がかりになるだけ |

形が合わない行は、「Line 5: Enter a valid domain or URL」のように、行の番号つきで赤く出る。直すまで、「Save」は押せないままである。

会社は API でも作れる。範囲は `value` を持つオブジェクトの配列で渡す。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/companies \
    -d '{"name":"Acme Corp","scope":[{"value":"ok.example.com"},{"value":"198.51.100.0/24"},{"value":"Acme Corp"}]}'
{"created":true,"id":3,"scope_added":3,"scope_invalid":0,"scope_skipped":0}
```

結びつけは、資産が登録されるときに起きる。この会社を作ってから、`ok.example.com` と、A レコードが `198.51.100.7` の `shop.ok.example.com` を登録したところ、次のようになった。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/companies \
    | jq -c '.[] | {name, asset_count, scope: [.scope[] | .kind]}'
{"name":"Acme Corp","asset_count":3,"scope":["domain","cidr","keyword"]}
```

結びついた三つは、Root domain の `ok.example.com`、Subdomain の `shop.ok.example.com`、それに、A レコードから自動で加わった IP の `198.51.100.7` である。IP は範囲の CIDR に入るので結びついた。Subdomain の登録で、親のドメインの `example.com` も Root domain に自動で加わったが、これは、どの会社の範囲にも入らず、「Unassigned」のままだった。

Root domain の行は範囲のドメインと同じ名前のときだけ結びついた。範囲に `example.com` を持つ会社を作っても、先に `blocked.example.com` を Root domain として登録してあれば、その行は結びつかなかった（再帰属の API、`POST /api/companies/reattribute` を呼んでも変わらなかった）。

会社の行の右には、「Edit」と「Append」とごみ箱がある。「Edit」は範囲の全体を置き換える。「Append」はいまの範囲に足す。

会社を消すと、確認のダイアログに、「Also delete all assets belonging to this company」のチェックが出る。チェックを外したまま消すと、資産は残り、会社との結びつきだけが外れる。ただし、残った会社の範囲に入る資産は、そちらに結びつけ直される。検証では、範囲が `example.com` の会社を消したところ、`shop.example.com` が、A レコードの IP を範囲に持つ別の会社に移った。チェックを入れて消すと、その会社に結びついた資産も一緒に消える（`assets_deleted` の件数が返る）。

```console
$ curl -s -X DELETE -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/companies/3 -d '{"delete_assets":true}'
{"assets_deleted":3,"deleted":1}
```

タスクを作るときに、この会社を選ぶ方法は [「タスクを作る: 目標、スコープ、制約」](../tasks/create.md)の「Linked company asset scope」にある。

## 消す

資産の行は、ごみ箱のアイコン、またはチェックを入れて見出しの右に出る「Delete selected (N)」で消せる。表の見出しのチェックボックスを押すと、いま表示しているページの行（既定で 50 行）を選べる。別のページの行は選ばれない。確認のダイアログには「This permanently deletes N asset records. This action cannot be undone.」と出る。API では `DELETE /api/assets` に、`{"ids":[…]}` を渡す。

```console
$ curl -s -X DELETE -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/assets -d '{"ids":[50,53]}'
{"deleted":2}
```

タスクごと消すときの、資産の扱いは [「一時停止、再開、削除、アーカイブ」](../tasks/control.md)にある。

## 外のデータを取り込む

サイドバーには「Asset sync」もある。外の ScopeSentry の MCP のサーバー（`http://your-host:8082/mcp` のような宛先と、API キー）につなぎ、プロジェクトかタスクを選んで、サブドメイン、サービス、アプリ、IP を取り込む。「Create a company per project and record it in the asset scope」にチェックを入れると、プロジェクトごとに会社も作る。

本書の検証環境には、つなぐ相手がないので、この画面は動かしていない。画面の文言とソースの記述から分かる範囲の説明である。つなぐ宛先と、取り込んだ資産の範囲は、[「使ってよい範囲」](../intro/authorized-use.md)に照らして、自分で決める。

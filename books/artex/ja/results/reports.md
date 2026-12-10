# レポート: 所見ごとの報告書

所見の名前と概要、それに証拠の数行だけを渡された人は、次に聞く。影響はどこまで及ぶのか。どうすれば再現できるのか。直すには何をすればいいのか。ARTEX は、所見が登録されるたびに、その所見だけの報告書を書く別のエージェントを動かす。タスク全体の報告書とは別のものである。

## 報告書を書くエージェント

所見ごとの報告書（画面では「Detailed report」）を書くのは、`reporter` というエージェントである。画面の名前は韓国語の「보고서 작성」で、Agents のページでは「Custom」の印が付く（[「エージェント: 役割ごとに分かれた LLM」](../how/agents.md)）。ワーカーが `report_finding` を呼んで所見を登録すると、そのたびにトリガーが働き、所見ごとに会話が一つ始まる。同時に走る会話は既定では 5 つまでである。会話はサイドバーの「Chat」に、次のような題で並ぶ。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/conversations \
    | jq -r '.conversations[:4][] | [.id, .agent_key, .title] | @tsv'
16	reporter	工具触发 · report_finding · task#17
15	reporter	工具触发 · report_finding · task#16
14	retester	复测 #12 · Server header discloses the implementation and its version
13	retester	复测 #12 · Server header discloses the implementation and its version
```

題の「工具触发」はツールの呼び出しで起動したこと、「复测」は再テストを意味する中国語である。

エージェントは既定のプロンプトに従って、次の順に動く。

1. `get_task_node_detail` で、所見の完全な証拠を読む。トリガーに添えられた証拠は、切り詰められていることがある。
2. `get_finding_traffic` で、所見に結びついた通信の一覧と、そのバージョン（`version`）を読む。一覧が空でも、報告書は書く。
3. `list_task_worker_traces` と `get_task_worker_trace` で、ワーカーの実行の記録を読み、所見がどう見つかり、どう確かめられたかを読み直す。
4. 報告書を Markdown で書き、`update_finding_report` で所見に保存する。読んだバージョンを、`evidence_version` として渡す。

既定のプロンプトが求める構成は、概要、影響と危害、影響の範囲、再現の手順、証拠、PoC、根本の原因、修正の提案である。このうち、証拠、再現の手順、修正の提案は欠かせない。証拠から裏づけられない内容は書かず、確かめていない箇所は「未検証」と書くことも、規律として含まれる。

既定のプロンプトの最後には「全程中文」とある。ただし、詳細な報告書の言語は System settings の出力の言語（`output_language`。既定は `en`）に従う。ARTEX がプロンプトの末尾に、本文では上書きできない言語の指示を足すからである（ソースのコメントによる）。「全程中文」と食い違うときは、ソースの設計では、足された指示が優先される。実在のモデルがどちらに従うかは、本書では確かめていない。`output_language` に日本語はないので、報告書を日本語で受け取る確かな方法は、本書では見つけられなかった（[「System settings: 全体の既定値」](../system/settings.md)）。本書の実行例では、報告書をスタブの台本が書いたので、報告書の言語は確かめていない。

このエージェントは最初の起動のときに一度だけ作られ、画面で書き換えることも消すこともできる。消したあとは、作り直されない（ソースの記述による）。消すと、詳細な報告書は書かれなくなる。所見の数だけ LLM の会話が増えるので、モデルの利用料も増える。

## 報告書が出る場所

詳細な報告書は次の場所に出る。

- 一覧の行を開いたところの「Detailed report」。右の「Copy」で、Markdown のまま写せる。
- 所見の詳細ページの「Detailed report」。
- 所見の書き出しの、Markdown の一括と分割（見出しは「상세 보고서」）と、JSON の `report`。

出ない場所もある。所見の CSV の書き出しには概要までしか入らない。タスクの「Report」のタブにも、詳細な報告書は入らない。書き出しの方法は [「Findings: 所見を整理する」](findings.md)にある。

![所見の詳細ページの Detailed report。先頭に、通信の証拠が変わったので報告書を書き直す必要がある、という通知が出ている](../images/screen-finding-report-stale.png)

この画面の報告書は、スタブの台本が書いたもので、既定のプロンプトが求める構成とは違う。

## 通信の証拠が変わったとき

報告書は書いた時点の通信の証拠のバージョンに結びついている。あとから所見に通信を結びつけると、証拠のバージョンが上がり、報告書が書かれたときのバージョンと食い違う。詳細ページの「Detailed report」の先頭には、「Traffic evidence changed, so the detailed report needs to be regenerated.」と出る。上の画像がその状態である。

書き直しを頼むための専用のボタンは、このバージョンの画面にはない。書き直しが要る所見は、JSON の書き出しの `report_stale` が `true` のものである。次のコマンドで、一覧が作れる。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" \
    'http://127.0.0.1:8787/api/exploration/findings/export?scope=all&format=json' \
    | jq -r '.[] | select(.report_stale) | [.finding_id, .name] | @tsv'
12	Server header discloses the implementation and its version
```

## タスクの報告書

タスクの詳細の「Report」のタブには、「Penetration Test Report (Markdown)」が出る。所見ごとの報告書とは別に、そのタスクの所見と、ARTEX に登録されている全資産の件数をまとめたものである。開くたびに、その時点の記録から作られ、生成時刻も開くたびに変わる。API では `GET /api/report?task=<タスクの番号>` で、同じ Markdown が返る。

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

先頭にはタスクの説明と目標、作った時刻、所見の件数（そのタスクの分で、最大 1000 件）と、資産の種類ごとの件数（全タスクを合わせた、システム全体の件数）が並ぶ。そのあとに、所見が一件ずつ、重大度の印（`[LOW]`）、名前、概要、「PoC / 증거」の証拠の順で続く。所見の状態に関係なく、そのタスクの所見がすべて入る。

## 書き出しの見出しの意味

所見の書き出しと、タスクの報告書の見出しは、韓国語で固定されている。画面の言語を変えても、`ARTEX_LANG` を設定しても変わらない。意味は次のとおりである。

| 見出し、項目 | 意味 | 出る場所 |
|---|---|---|
| 침투 테스트 보고서 | 侵入テストの報告書 | タスクの報告書 |
| 작업 목표 | タスクの目標 | タスクの報告書 |
| 생성 시각 | 作った時刻 | どちらも |
| 요약 | 要約 | どちらも |
| 확인된 취약점 | 確認された脆弱性（`N건` は N 件） | タスクの報告書 |
| 자산 | 資産 | タスクの報告書 |
| 취약점 | 脆弱性 | タスクの報告書 |
| PoC / 증거 | PoC と証拠 | タスクの報告書 |
| 취약점 요약 보고서 | 脆弱性の要約報告書 | 所見の書き出し |
| 취약점 총계 | 脆弱性の総数 | 所見の書き出し |
| 심각도、개수 | 重大度、件数。行の 심각、높음、중간、낮음 は、Critical、High、Medium、Low | 所見の書き出し |
| 취약점 상세 | 脆弱性の詳細 | 所見の書き出し |
| 유형、상태、소속 작업、발견 시각 | 種別、状態、所属するタスク、見つかった時刻 | 所見の書き出し |
| 개요、증거、상세 보고서 | 概要、証拠、詳細な報告書（「개요」は、分割の書き出しと CSV にある） | 所見の書き出し |
| 이름 | 名前（CSV の列） | 所見の書き出し |
| 트래픽 증거 개수、트래픽 증거 ID | 通信の証拠の件数、通信の証拠の ID（CSV の列） | 所見の書き出し |
| 관련 트래픽 증거 | 関連する通信の証拠（結びつけた通信があるときと、報告書が古くなっているときだけ出る） | 所見の書き出し |

見出しの下の中身は別の言語になりうる。所見の名前、概要、証拠は、ワーカーが書いた言語、詳細な報告書は、出力の言語（`output_language`）で出る。一つの書き出しに、韓国語の見出し、ワーカーの言語の概要、中国語の詳細な報告書が混ざることがある。人に渡す前に、読める言語に整える必要がある。

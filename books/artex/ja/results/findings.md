# Findings: 所見を整理する

所見が 10 件を超えると、読む順番を決めるだけで手間がかかる。重大度の高いものから見たい。あるタスクの分だけ見たい。直ったと聞いたので、確かめ直したい。「Findings」の画面には、そのための操作が一覧、一行、詳細ページの三つの層に分かれて並んでいる。基本の読み方は [「Findings: 所見とレポートを読む」](../basics/read-results.md)で説明した。

## 一覧を絞る、まとめる

表の上には、絞り込みの部品が並ぶ。

| 部品 | 働き |
|---|---|
| 検索欄（Search vulnerability content） | 所見の内容を検索する |
| `All`、`Critical`、`High`、`Medium`、`Low` | 重大度で絞る |
| 状態、種別（Vulnerability type）、タスク | それぞれのドロップダウンで絞る。タスクの「Unlinked / deleted task」は、元のタスクを持たない所見だけを出す |
| `By severity`、`By time` | 並び順を、重大度か時刻から選ぶ |

元のタスクを持たない所見は、タスクを消すときに、所見を一緒に消す選択を外したままにした場合に残る（[「一時停止、再開、削除、アーカイブ」](../tasks/control.md)）。

右上の三つのボタンは表の見せ方を切り替える。

- `All vulnerabilities`: すべての所見が一つの表に並ぶ。
- `By task`: タスクごとの行にまとまる。行には、タスクの名前と番号、説明、タスクの状態、重大度ごとの件数、最後の所見の時刻が出る。左の矢印で開くと、そのタスクの所見の表になる。
- `By asset`: 左に資産の木が出る。枝を選ぶと、その資産に結びついた所見に絞られる。

![By task の表示。タスクごとの行が並び、最初の行を開くと、そのタスクの所見の表が出ている](../images/screen-findings-by-task.png)

資産の木は `Company`、`Root domain`、`Subdomain`、`IP`、`App`、`Service`、`Endpoint` の階層である。どの資産にも結びつかない所見は、`Unlinked` の枝にまとまる。この検証環境の所見は、どれも資産に結びついていないので、木には、「未关联资产」という枝が一つだけ出る。枝の名前はこのバージョンでは中国語で固定されている。

表の左端のチェックボックスで、行を選べる。選ぶと、右上の「Export」の左に `N selected` と出る。

## 一行を開く

行の左の矢印を押すと、その場で一行が開く。

![開いた一行。名前、種別、重大度を直す欄と Save のボタン、証拠、詳細な報告書がある](../images/screen-finding-expanded.png)

上の段は所見の名前、種別（Type）、重大度を直す欄である。直して「Save」を押すと、「Saved」と出る。名前を空にすると、種別が名前の代わりになる。

その下に、証拠（Evidence）と、詳細な報告書（Detailed report）が並ぶ。報告書の右の「Copy」は本文を Markdown のままクリップボードに写す。詳細な報告書を書くエージェントと、本文の構成は、[「レポート: 所見ごとの報告書」](reports.md)で説明する。

状態は行の「Status」のドロップダウンで変える。選ぶと、「Marked as "Fixed"」のように通知が出る。九つの状態の使い分けは [「Findings: 所見とレポートを読む」](../basics/read-results.md)にある。

## `Retest`: 直ったかを確かめ直す

直したので確かめてほしい、と頼まれたとき、所見の証拠を自分で読み直して「直ったようだ」と書くのは危うい。最初に所見を書いたのが LLM なら、確かめ直すのも別の LLM に、独立した会話で任せたい。それが `Retest` である。

行の「Retest」か、詳細ページの「Start retest」を押すと、ダイアログが開く。

![Finding retest のダイアログ。説明文と、Additional notes の欄、Cancel と Start retest のボタンがある](../images/screen-finding-retest-dialog.png)

再テストのエージェント（`retester`）は元の証拠、元のタスクの制約、ここで書いたメモを読み、独立した会話で、元の問題だけを確かめる。メモ欄（Additional notes）には、直したバージョンの番号や、使うアカウントのような条件を書ける。上限は 4000 文字である。既定のプロンプトは全体の走査を始めることも、新しいタスクを作ることも、所見を重複して登録することも禁じている。

結論は次の三つのどれかになる。

| 結論 | 意味 |
|---|---|
| `Reproduced` | 元の問題が、いまも再現した |
| `Fixed` | 元の条件では起きなくなり、比べる対照は動いている。証拠がそれを支えている |
| `Inconclusive` | 確かめきれない。ログインの状態がない、標的に届かない、証拠が足りない、など |

既定のプロンプトは一度の失敗だけでは `Fixed` としないよう指示している。結論が `Fixed` で、会話が正常に終わったときだけ、所見の状態が自動で `Fixed` に変わる。ほかの結論では、状態は変わらない。

再テストが走っているあいだ、行の「Retest」は回り続ける「Retesting」に変わり、押すと、Chat の画面でその会話が開く。同じ所見に、走っている再テストがあるときに、もう一度始めようとすると、「This finding is already being retested. Check the existing session」と出る。タスクの Findings のタブに並ぶ、引き継ぎ元のタスクの所見は読み取り専用なので、「Retest」は出ない。

詳細ページの「Finding retest」には、これまでの再テストが新しい順に残る。

![所見の詳細。Finding retest の欄に、Fixed と Reproduced の二つの履歴が並び、右の Status は Fixed になっている](../images/screen-finding-retest.png)

この例では同じ所見に、二回の再テストを走らせた。一回目はメモなし、二回目は「The fix v2 is deployed. Verify the original request again.」というメモ付きである。各履歴には結論の一文、メモ、「Retest evidence」（Markdown の手順と観察）、会話を開く「View session」が付く。

この画面の結論は、スタブの台本が返したものである。台本は、メモに `fix v2` があれば `Fixed`、なければ `Reproduced` を返す。どちらの実行でも、標的の `Server` ヘッダーは変わっていない。`Fixed` で状態が変わる仕組みを見せるための例で、実在のモデルが標的を調べ直した結果ではない。

タスクの詳細の「Retests」のタブからも、そのタスクの所見の再テストを始められる。

## `Deep-dive`: 見つけた問題を掘り下げる

低い重大度で見つかった問題が、もっと深刻な問題の入り口かもしれない。そう思ったとき、人が新しいタスクを作り直すと、元のタスクの記録と離れてしまう。`Deep-dive` は、元のタスクに、掘り下げの指示を足す。

行の「Deep-dive」を押すと、ダイアログが開く。

![Deep-dive on vulnerability のダイアログ。優先度 10 のワーカー向けインテントを元のタスクに作るという説明と、Attack description の欄がある](../images/screen-finding-deepdive-dialog.png)

欄の名前は `Attack description` である。確かめたい経路、境界の条件、目標、期待する証拠を、4000 文字までで書く。「Create deep-dive intent」を押すと、元のタスクに、優先度 10 のワーカー向けインテントが足される。インテントは所見の資産の紐づけを引き継ぐ。

元のタスクが `Done` でも、インテントは足せる。タスクは動かし直され、インテントが終わると、また `Done` に戻る。

```console
$ docker logs artex 2>&1 | grep 'task 16' | tail -2
2026/12/09 21:46:53 [worker work#2] task 16 领取意图 #106
2026/12/09 21:46:53 [worker work#2] task 16 意图 #106 结束: done (写回 事实1 资产0 漏洞1)
```

`#106` が、「Deep-dive」で作ったインテントである。インテントの記録を API で読むと、優先度は `10`、作った主体（`origin`）は `human` で、本文に元の所見の番号（`source_finding_id`）が入っている。

スタブの台本は入力した説明を読まず、最上位のページへの `curl` をもう一度実行して、同じ所見を新しく一件登録した。実在のモデルなら、説明に書いた経路を調べる。

元のタスクが残っていない所見には、「Deep-dive」は出ない。

## 詳細ページと系譜

所見の名前を押すと、詳細ページが開く。上の「Overview」には、概要、再テスト、証拠、結びつけた通信、詳細な報告書が縦に並び、右のカードに、番号、重大度、状態、種別、資産、タスク、発見の時刻が出る。結びつけた通信は [「Traffic: 通信を記録して証拠にする」](traffic.md)で説明する。

「Lineage」のタブは、その所見がどのインテントから生まれたかを、グラフで見せる。

![Lineage のタブ。Start point から Intent chain の線で Intent につながり、Yields の線で Finding につながる](../images/screen-finding-lineage.png)

左から、タスクの起点（`Start point`）、インテント（`Intent`。`P5` は優先度が 5 であること、`Done` は終わったこと）、所見（`Finding`）が、線で結ばれる。線の `Intent chain` は、インテントが何から導かれたか、`Yields` は、インテントが何を生んだかを表す。起点のカードの先頭は「任务起点」という中国語の接頭辞である。グラフの読み方は [「二つのグラフ: 探索の記録と資産の地図」](../how/graphs.md)にある。

所見が、どの調査の流れから出たかを確かめたいときは、まずここを見る。インテントが標的の関係のない場所を調べていたなら、所見の根拠は薄い。

## 書き出す

所見を、ほかのツールや報告書に渡すときは、書き出す。表の右上の「Export」を押す。

![Export vulnerabilities のダイアログ。範囲に、現在の絞り込み結果、すべて、選んだもの。形式に、Markdown の一括、Markdown の分割、CSV、JSON](../images/screen-findings-export.png)

範囲は三つから選ぶ。

- 「Export current filter results」: 画面に出ている絞り込みの結果。
- 「Export all」: 絞り込みと関係なく、すべての所見。
- 「Export N selected」: 表で選んだ行。

形式は四つから選ぶ。

| 形式 | 中身 |
|---|---|
| Markdown combined report | 1 つの `.md`。件数の集計と、所見ごとの概要、証拠、詳細な報告書 |
| Markdown split files | 所見ごとに 1 つの `.md` を入れた `.zip`。結びつけた通信がある所見は、`evidence/` の下に、その通信の元データも入る |
| CSV table | 1 つの `.csv`。UTF-8 で、先頭に BOM が付く |
| JSON | 1 つの `.json`。所見の配列 |

ファイル名は `findings-20261209-215052.zip` のように、書き出した時刻が入る。Markdown と CSV の見出しは、韓国語で固定されている。画面の言語を変えても変わらない。見出しの意味は [「レポート: 所見ごとの報告書」](reports.md)にある。

画面を使わず、API からも書き出せる。認証の付け方は [「`curl` と `jq` で API からタスクを作る」](../recipes/api-task.md)にある。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" \
    'http://127.0.0.1:8787/api/exploration/findings/export?scope=selected&ids=5&format=csv' \
    | tail -c +4 | head -n 1
ID,이름,유형,심각도,상태,소속 작업,발견 시각,개요,트래픽 증거 개수,트래픽 증거 ID
```

`tail -c +4` は、先頭の BOM（3 バイト）を飛ばしている。`scope` は `selected`（`ids` に所見の番号をコンマで並べる）、`filtered`、`all` のどれかで、`format` は `md-single`、`md-zip`、`csv`、`json` のどれかである。`scope=filtered` では、画面の絞り込みと同じ意味で、`severity`、`status`、`vulnclass`、`task_id`、`q`（検索）、`sort`、`asset_scope` を渡せる。

この例の JSON の項目は 16 個である。`traffic_bindings` や `assets` のように、値があるときだけ付く項目もある。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" \
    'http://127.0.0.1:8787/api/exploration/findings/export?scope=selected&ids=5&format=json' \
    | jq -c '.[0] | keys'
["evidence","evidence_version","finding_id","id","name","report","report_evidence_version","report_stale","severity","status","summary","task_description","task_id","traffic_count","ts","vulnclass"]
```

`status` と `severity` は画面の表示（`Confirmed`、`Low`）でなく、内部の値（`confirmed`、`low`）で出る。`report` が詳細な報告書、`report_stale` は、通信の証拠が変わったので報告書を書き直す必要がある、という印である。

## 消す

行の右端のゴミ箱のアイコンで、所見を消せる。確認のダイアログには「This permanently deletes the item. It is also removed from the vulnerability list, the task's vulnerability tab, and the exploration graph. This action cannot be undone.」と出る。一覧、タスクの Findings のタブ、探索グラフから消え、元には戻せない。画面の幅が足りないと、右端のアイコンは切れる。消す前に、書き出しておく。

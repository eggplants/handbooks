# 何が起きたかを調べる

朝、`web` のページが昨日と違う内容に変わっている。更新をかけた覚えはない。夜のうちに自動更新が走ったのか、誰かが画面から押したのか。Arcane には、起きたことを調べる場所が 3 つある。Event Log、アクティビティ、ジョブである。

## Event Log: 起きたことの一覧

サイドバーの Event Log は、Arcane が把握した出来事を新しい順に並べる。コンテナの作成、開始、停止、削除、イメージの取得とタグ付け、プロジェクトのデプロイ、Git 同期、自動更新が並ぶ。Arcane の画面や CLI から行った操作だけでなく、ホストの Docker に直接打ったコマンドの結果も載る（ソースで確かめた）。

![Event Log。Git 同期、プロジェクトのデプロイ、イメージの取得、自動更新が新しい順に並ぶ](../images/screen-events.png)

上の件数は全体、情報（Info）、成功、警告（Warning）、エラーの数である。検索欄に加えて、エージェント、種類（Type）、重大度（Severity）で絞り込める。たとえば、種類で「システム · Auto update」に絞ると、自動更新の出来事だけが残る。

Event Log に残る期間は短い。ソースを読むと、6 時間ごとに走る `event-cleanup` というジョブが、36 時間より古い出来事を削除している。この期間は設定では変えられない。1 週間前のイメージの取得や更新を調べたいときは、次のアクティビティを見る。

## アクティビティ: 時間のかかる操作の経過

イメージの取得、更新の確認、自動更新のような、時間のかかる操作はアクティビティとして記録される。サイドバーの下にある波形のボタンを押すと、アクティビティセンターが開き、最近の操作と、その状態が並ぶ。

![アクティビティセンター。画像の取得、自動アップデート、画像の更新確認が並ぶ](../images/screen-activity-center.png)

CLI では `arcane-cli activities` で調べる。

```console
$ arcane-cli containers update web --agent 0

  ✓ Container web updated successfully
$ arcane-cli activities list --agent 0 -n 3 --json | jq -r '.data[] | [.type, .status, .resourceType + "/" + .resourceName, .startedBy.username] | @tsv'
auto_update	success	container/web	arcane
image_update_check	success	image/localhost:5000/acme/web:1	System
image_pull	success	image/localhost:5000/acme/web:1	arcane
```

最後の列が操作を始めた人である。画面や CLI から更新したものは、ログインしているユーザーの名前（`arcane`）になる。スケジュールで動いたものと、Webhook で動いたものは、`System` になる（ソースで確かめた）。詳細の「Started By」には、`arcane` ではなく表示名の `Arcane Admin` が出る。なお、更新の確認（`image_update_check`）は、手で実行しても `System` と出る。朝の疑問は `auto_update` の行のこの列で分かる。

1 つのアクティビティの詳細は `activities get` で見る。実行中に出たメッセージが、順に並ぶ。

```console
$ arcane-cli activities get $(arcane-cli activities list --agent 0 -n 1 --json | jq -r '.data[0].id') --agent 0

  Activity Details
  ID                 55f6e71b-77f3-4839-89b3-4033767caa6b
  Type               auto_update
  Status             success
  Resource           container/web
  Progress           100%
  Step               Planning updates
  Started By         Arcane Admin
  Started            2026-12-10T00:05:53Z
  Ended              2026-12-10T00:05:54Z
  Duration           412ms

  Messages
2026-12-10T00:05:53Z [info] 1: Pulling from acme/web
2026-12-10T00:05:53Z [info] Digest: sha256:e09eeaef3785e68112d01d46fd42056613bccb74007df8f510f2899fc899f60c
2026-12-10T00:05:53Z [info] Status: Downloaded newer image for localhost:5000/acme/web:1
2026-12-10T00:05:54Z [info] Found 1 pending image update records
2026-12-10T00:05:54Z [success] Container updated
```

手で押した更新も、種類は `auto_update`（画面では「自動アップデート」）と表示される。更新の方法は「Started By」の欄で見分ける。

`--type` で種類を、`--status` で状態（queued、running、success、failed、cancelled）を絞れる。失敗した操作だけを見るときは、`--status failed` を使う。実行中のアクティビティは `activities cancel` で中断する。

終わったアクティビティは、30 日を過ぎるか、環境ごとに 1000 件を超えると、古いものから消える。Settings の `activityHistoryRetentionDays`（既定は 30）と `activityHistoryMaxEntries`（既定は 1000）で決まる。掃除は、Event Log と同じジョブが行う。

## ジョブ: 決まった時刻に動くもの

Arcane は決まった時刻に動く仕事を、ジョブとして持っている。更新の監視、自動更新、掃除、健康診断などである。一覧は `arcane-cli jobs list` で見る。ジョブはエージェントごとにある。

```console
$ arcane-cli jobs list --agent 0 --json | jq -r '.jobs[] | [.id, .schedule, (if .enabled then "有効" else "無効" end)] | @tsv'
analytics-heartbeat	automatic (checked hourly; sent once per 24h)	有効
auto-heal	*/5 * * * *	無効
auto-patch	0 3 * * *	無効
auto-update	0 0 * * *	無効
docker-client-refresh	*/5 * * * *	有効
environment-health:0	*/2 * * * *	有効
event-cleanup	0 */6 * * *	有効
expired-sessions-cleanup	0 0 * * *	有効
filesystem-watcher	continuous	有効
image-polling	0 * * * *	有効
ldap-sync	0 * * * *	無効
scheduled-prune	0 0 * * *	無効
upgrade-log-cleanup	15 * * * *	有効
vulnerability-risk		有効
vulnerability-scan	0 0 * * *	無効
```

既定で無効なのは、`auto-update`（自動更新）、`auto-heal`（異常なコンテナの再起動）、`auto-patch`（イメージの自動パッチ）、`scheduled-prune`（定期的な剪定）、`vulnerability-scan`（脆弱性スキャン）、`ldap-sync` である。それぞれを有効にするスイッチは、Settings の画面にある。このうち自動更新は[「イメージの更新を検出して、反映する」](../updates/README.md)で、剪定は[「未使用のものを消す」](../images/prune.md)で触れた。

`analytics-heartbeat` は既定で有効で、1 時間ごとに確認し、24 時間に 1 回、匿名の利用状況を送る。止め方は[「Arcane が自分から出す通信」](../ops/privacy.md)で説明する。

待たずに今すぐ動かすときは、`jobs run` に、ジョブの ID を渡す。

```console
$ arcane-cli jobs run event-cleanup --agent 0

  ✓ Job accepted
  Run ID             2c0c459e-5e01-45a8-aac1-35b3de8e2d05
  Status             queued
```

ジョブの実行もアクティビティに記録される（種類は `job_run`。ソースで確かめた）。スケジュールを変えるには、Settings の画面か `arcane-cli settings set` で、`autoUpdateInterval` や `eventCleanupInterval` のような `…Interval` の設定を書き換える。`jobs schedules update` で変えられるのは、エージェントの健康診断、イベントの掃除、期限切れのセッションの掃除の 3 つだけである。

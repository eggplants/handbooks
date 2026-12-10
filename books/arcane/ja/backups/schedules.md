# 決まった時刻にバックアップする

手で押すバックアップは取り忘れた日に限って必要になる。Arcane は cron の書式で決めた時刻に、バックアップを自動で取り、古いものは残す数を決めて消せる。

## ボリュームごとのスケジュール

CLI では `arcane-cli volumes backups policy update` で決める。画面ではボリュームの「バックアップ」のタブの「スケジュールを追加」から決める（画面での作成は、動かして確かめていない）。ここでは、動作を短い時間で確かめるために、毎分（`* * * * *`）、残す数は 2 にした。

| 項目 | CLI のオプション | 内容 |
|---|---|---|
| 有効 | `--enabled` | スケジュールの入り切り |
| スケジュール | `--schedule` | 5 つの欄の cron 式 |
| 残す数 | `--retention` | 残すバックアップの数。0 にすると、古いバックアップを消さない（ソースで確かめた） |
| 保存先 | `--local` / `--s3` / `--s3-destination` | ローカル、S3、または両方 |
| 停止 | `--stop-containers` | バックアップのあいだ、そのボリュームを使うコンテナを止める |

```console
$ arcane-cli volumes backups create appdata --agent 0 > /dev/null
$ arcane-cli volumes backups policy update appdata --schedule '* * * * *' --retention 2 --enabled --local --agent 0

  ✓ Backup policies for volume appdata saved successfully

  Backup Policies: appdata
  S3 Available       false

┌──────────────────────────────────────┬─────────┬───────────┬───────────┬─────────────────┬───────┬────┬────────────────┐
│ ID                                   │ ENABLED │ SCHEDULE  │ RETENTION │ STOP CONTAINERS │ LOCAL │ S3 │ S3 DESTINATION │
├──────────────────────────────────────┼─────────┼───────────┼───────────┼─────────────────┼───────┼────┼────────────────┤
│ 8b29281e-7fec-429e-833b-4bfa9545fe76 │ Yes     │ * * * * * │ 2         │ No              │ Yes   │ No │                │
└──────────────────────────────────────┴─────────┴───────────┴───────────┴─────────────────┴───────┴────┴────────────────┘
$ arcane-cli volumes backups list appdata --agent 0 --json | jq -r '.data[] | [.trigger, .status, .createdAt[11:19]] | @tsv'
scheduled	succeeded	01:38:00
scheduled	succeeded	01:37:00
manual	succeeded	01:35:23
```

スケジュールは毎分動いたが、残っているのは新しい 2 回分と、手で取った 1 つだけである。残す数が数えるのは、スケジュールで取ったバックアップだけで、手で取ったものは数に入らず消えない。表の `STOP CONTAINERS` の列で、止めて取るかどうかが分かる。

### `--stop-containers`: コンテナを止めて取る

データベースのように絶えず書き込むアプリケーションは、書き込みの途中で取ると、整合の取れないスナップショットになりうる（動かして確かめていない）。そのボリュームを使っているコンテナを、取るあいだだけ止めるには、スケジュールで `--stop-containers` を付ける。

```console
$ docker inspect user1 --format '{{.State.Status}} {{.State.StartedAt}}'
running 2026-12-10T01:38:38.872940614Z
$ arcane-cli volumes backups policy update appdata --schedule '* * * * *' --retention 2 --enabled --local --stop-containers --agent 0 > /dev/null
$ docker inspect user1 --format '{{.State.Status}} {{.State.StartedAt}}'
running 2026-12-10T01:39:11.253126498Z
```

コンテナは `running` のままだが、起動した時刻（`StartedAt`）がスケジュールの時刻のあとに変わった。バックアップのために、いったん止まって、起動し直したことが分かる。止めている時間は取るのにかかる時間である。

ボリュームのバックアップが止めるかどうかは、スケジュールの `--stop-containers` で決まる。手で取るバックアップが止めるかどうかは、確かめていない。プロジェクトのバックアップは、画面の作成ダイアログに「バックアップ中はコンテナを停止する」のスイッチがあり、既定で入っている（[「プロジェクトと Arcane 自身を戻す」](restore.md)）。

## 全体に掛かるスケジュール

ボリュームやプロジェクトが多いときは、1 つずつスケジュールを決めるのは大変である。「システム」の下の「バックアップ」の「Schedules」のタブには、システム、Projects、Volumes の 3 つの区画がある。それぞれの「スケジュールを追加」で、全体に掛かるスケジュールを決める。

![バックアップの Schedules のタブ。システム、Projects、Volumes の区画が並ぶ](../images/screen-backup-schedules.png)

システム（Arcane 自身のデータ）のスケジュールは、CLI では `arcane-cli admin backups policies update` で決める。オプションはボリュームのものとほぼ同じである。システムのバックアップにはリカバリーキーが要るので、先にキーを作っておく。

```console
$ arcane-cli admin backups recovery generate --save --agent 0 > /dev/null 2>&1
$ arcane-cli admin backups policies update --schedule '* * * * *' --retention 2 --enabled --local --agent 0

  ✓ Backup policies updated successfully

  System Backup Policies
  Recovery Key       Configured

┌──────────────────────────────────────┬─────────┬───────────┬───────────┬───────┬───────┬────────────────┬──────────┐
│ ID                                   │ ENABLED │ SCHEDULE  │ RETENTION │ LOCAL │ S3    │ S3 DESTINATION │ LAST RUN │
├──────────────────────────────────────┼─────────┼───────────┼───────────┼───────┼───────┼────────────────┼──────────┤
│ 5c8e4438-00bb-4e6c-8ad7-802d91ab2800 │ true    │ * * * * * │ 2         │ true  │ false │                │          │
└──────────────────────────────────────┴─────────┴───────────┴───────────┴───────┴───────┴────────────────┴──────────┘
$ arcane-cli admin backups create --agent 0 > /dev/null
$ arcane-cli admin backups list --agent 0 --json | jq -r '.data[] | select(.trigger != "manager") | [.trigger, .status, .createdAt[11:19]] | @tsv'
scheduled	succeeded	01:43:00
scheduled	succeeded	01:42:00
manual	succeeded	01:40:02
```

こちらも、スケジュールで取ったものだけが、2 つに数えられる。手で取った 1 つは、そのまま残った。

Projects と Volumes のスケジュールでは、対象の選び方が `all`、`allowlist`、`blocklist` の 3 通りある（ソースで確かめた）。`allowlist` は選んだものだけ、`blocklist` は選んだもの以外のすべてを対象にする。画面の「Schedules」のタブからの作成は、動かして確かめていない。

## 管理されなくなったバックアップの扱い

スケジュールを消したり、ボリュームを消したりすると、そのスケジュールで取ったバックアップは、どのスケジュールにも管理されなくなる。復元の前に自動で取る安全のためのバックアップも、同じ扱いである。Schedules のタブの下には「このサーバーでは、削除されたボリュームやスケジュール、および安全のためのバックアップは、7 日後に削除されます。」と出る。この日数は Settings の `unmanagedBackupRetentionDays`（既定は 7）で決まる。0 にすると、これらは消えずに残る。システムのバックアップはリカバリーキーを決めていないあいだも消えない（どちらもソースで確かめた）。この削除は、日数が経つのを待たないと確かめられないので、動かしていない。

```console
$ arcane-cli settings list --agent 0 | grep -E 'unmanagedBackupRetentionDays'
│ unmanagedBackupRetentionDays          │ integer  │ 7                                                                                                │ default │ no     │
```

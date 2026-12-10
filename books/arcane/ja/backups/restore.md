# プロジェクトと Arcane 自身を戻す

`wiki` というプロジェクトの、ページのデータを入れたボリュームを、誤って書き換えてしまったとする。ボリューム 1 つだけなら、[「ボリュームの中身を見る、守る」](../volumes/README.md)の方法で戻せる。プロジェクトの `compose.yaml` と、ボリュームの中身を、同じ時点に揃えて戻したいときは、プロジェクトのバックアップを使う。

## プロジェクトをバックアップする

プロジェクトの詳細の「バックアップ」のタブで、「今すぐバックアップしてください」を押す。ダイアログではボリュームのデータを含めるか、バックアップ中にコンテナを止めるか、保存先をどこにするかを決める。

![プロジェクトのバックアップのダイアログ。含めるボリューム、コンテナの停止、保存先を選ぶ](../images/screen-project-backup-dialog.png)

「バックアップ中はコンテナを停止する」は、既定で入っている。このプロジェクトの、動いているコンテナだけが、取るあいだ止まり、取り終わると起動し直される。このプロジェクトの止まっているコンテナと、ほかのプロジェクトのコンテナは、そのままである。画面の「バックアップ先」には「地域限定」と出るが、これは Local（ローカル）の誤訳である。

バックアップにはプロジェクトのファイル（`compose.yaml` や `.env`）と、選んだボリュームのデータが入る。バックアップが済むと、一覧に出る。

![プロジェクトのバックアップのタブ。取ったバックアップが一覧に出ている](../images/screen-project-backups.png)

## プロジェクトを戻す

ボリュームのデータを書き換えてから、戻す。

```console
$ curl -s localhost:8300
welcome to the wiki
$ docker exec wiki-web-1 sh -c 'echo changed > /usr/share/nginx/html/index.html; rm /usr/share/nginx/html/two.html'
$ curl -s localhost:8300
changed
$ curl -s -o /dev/null -w '%{http_code}\n' localhost:8300/two.html
404
```

一覧の行のメニューから「復元」を選ぶ。ダイアログで、戻すもの（プロジェクトのファイル、ボリューム）と、戻したあとに再デプロイするかを選ぶ。

![プロジェクトの復元のダイアログ。プロジェクトのファイルと、wiki_data のボリュームを選んでいる](../images/screen-project-restore.png)

戻す前に、Arcane はいまの状態を安全のためにバックアップする。戻すのに失敗したときは、そのバックアップで元に戻る（ソースで確かめた）。この例では、画面の操作が呼ぶ API を、スクリプトから呼んだ。画面から押して戻したときも、同じ結果になった。

```console
$ curl -s localhost:8300
welcome to the wiki
$ curl -s -o /dev/null -w '%{http_code}\n' localhost:8300/two.html
200
$ docker ps --format '{{.Names}} {{.Status}}' --filter name=wiki
wiki-web-1 Up 17 seconds
```

書き換えた `index.html` は元に戻り、消した `two.html` も戻った。コンテナは止まって起動し直されたので、「Up」の時間が短い。行のメニューには「Restore as new project」もある。バックアップを元に、別の名前のプロジェクトを作るものである。これは、動かして確かめていない。

プロジェクトのバックアップは、CLI にコマンドがない。画面か、API で行う。

## Arcane 自身をバックアップして戻す

Arcane のデータ（ユーザー、設定、保存先、秘密の値など）は、システムのバックアップで守る。取るには、リカバリーキーが要る（[「バックアップの保存先とリカバリーキー」](README.md)）。ここでは、目印に Arcane の変数 `MARK` を作ってから、バックアップを取る。キーは `~/recovery-key` に写してある。

```console
$ arcane-cli admin backups recovery generate --save --agent 0 | tee ~/recovery-out

  Generated Recovery Key
RO4PSA-C5IDD4-HT47EX-APC7JF-5K2OTU-F63W3D-YZ5RLJ-7AUGT6

  ✓ Recovery key stored on the server

  Store this recovery key somewhere safe. Backups encrypted with it cannot be restored without it.
$ arcane-cli variables create --key MARK --value before

  ✓ Variable MARK created successfully
  ID                 fac19082-8cc9-406b-81d6-eb3721292a80
  Key                MARK
  Secret             false
  Inject             false
  Scope              all agents
$ arcane-cli admin backups create --agent 0

  ✓ Backup system-5410aef4-4a66-488d-b994-0cc2d1eb64b1 created successfully
  ID                 system-5410aef4-4a66-488d-b994-0cc2d1eb64b1
  Status             running
  Destination        local
$ arcane-cli admin backups list --agent 0

┌─────────────────────────────────────────────┬───────────┬─────────┬─────────────┬─────────┬────────────────┬──────────────────┐
│ ID                                          │ STATUS    │ TRIGGER │ DESTINATION │ SIZE    │ S3 DESTINATION │ CREATED          │
├─────────────────────────────────────────────┼───────────┼─────────┼─────────────┼─────────┼────────────────┼──────────────────┤
│ system-5410aef4-4a66-488d-b994-0cc2d1eb64b1 │ succeeded │ manual  │ local       │ 6.1 MiB │                │ 2026-12-10 00:21 │
└─────────────────────────────────────────────┴───────────┴─────────┴─────────────┴─────────┴────────────────┴──────────────────┘
```

マネージャーでシステムのバックアップを取ると、つながっているリモートのエージェントでも、同じ ID のバックアップが同時に取られる。画面の一覧には、docker02 の行がトリガー「マネージャー」で並ぶ。CLI の例では一覧から `manager` の行を除いて、docker01 のバックアップだけを見ている。

![システムのバックアップの一覧。docker01 の手動のバックアップと同じ ID の行が、docker02 にトリガー「マネージャー」で並ぶ](../images/screen-backups-list.png)

バックアップを取ったあとに、変数 `MARK` を消して、別の変数 `OTHER` を足した。

```console
$ arcane-cli variables delete $(arcane-cli variables list --json | jq -r '.[0].id') --yes

  ✓ Variable deleted successfully
$ arcane-cli variables create --key OTHER --value after

  ✓ Variable OTHER created successfully
  ID                 32459dcb-6cd4-48d7-8c45-514817fc6ce5
  Key                OTHER
  Secret             false
  Inject             false
  Scope              all agents
$ arcane-cli variables list --json | jq -r '.[].key'
OTHER
```

戻すには、バックアップの ID と、リカバリーキーを渡す。

```console
$ arcane-cli admin backups restore $(arcane-cli admin backups list --agent 0 --json | jq -r '[.data[] | select(.trigger=="manual")][0].id') --agent 0 --force --recovery-key "$(cat ~/recovery-key)"

  ✓ Arcane system restore started

  Arcane will restart while the restore is applied; the server may be unavailable for a short time.
$ arcane-cli variables list --json | jq -r '.[].key'
MARK
$ docker ps --format '{{.Names}} {{.Status}}' --filter name=arcane
arcane Up 16 seconds
$ arcane-cli admin backups list --agent 0 --json | jq -r '.data[] | select(.trigger != "manager") | [.trigger, .status] | @tsv'
safety	succeeded
manual	succeeded
```

戻した直後に確かめると、Arcane のコンテナは起動し直されていた（`Up` の時間が短い）。変数はバックアップの時点の `MARK` に戻り、あとから足した `OTHER` は消えた。戻す前に、安全のためのバックアップ（`safety`）が自動で取られている。

キーを Arcane に保存してあっても、CLI では `--recovery-key` が必ず要る。付けないと、`recovery key is required; pass --recovery-key` で断られた。画面から戻す操作は動かして確かめていない。

システムの復元は Arcane の現在のデータベース、ユーザー、設定、保存先、秘密の値を、バックアップの時点のものに置き換える。プロジェクトのファイルには手を付けない。システムのバックアップには、プロジェクトのファイルが入らないためである（ソースで確かめた。Schedules のタブの「システム」の区画にも、プロジェクトはプロジェクトのバックアップで取る、と書かれている）。プロジェクトを守るには、プロジェクトごとのバックアップも取っておく。

### 別の Arcane で見つける

ホストごと失ったときは、新しい Arcane に、元のリカバリーキーを取り込み、同じバケットと同じプレフィックスの S3 の保存先を登録すると、バックアップを見つけられるはずである。`arcane-cli admin backups discover` は保存先の中のバックアップを探す。同じ Arcane での `discover` は[「バックアップの保存先とリカバリーキー」](README.md)で動かして確かめたが、別の Arcane は用意していないので、確かめていない。

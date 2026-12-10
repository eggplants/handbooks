# イメージの更新を検出して、反映する

社内のレジストリにある `acme/web:1` を、`web` というコンテナで動かしている。新しいイメージが push されたかどうかを、これまでは `docker pull` で確かめていた。Arcane はレジストリを定期的に調べて、更新を一覧に出す。反映は手で押すことも決まった時刻に任せることもできる。

## 更新があるかを調べる

Arcane は、コンテナが使っているイメージのタグについて、レジストリの最新の digest を調べ、ホストにあるイメージの digest と比べる。違えば、更新ありである。調べる頻度は Settings の「自動化」にある「画像更新監視ツール」で決める。既定では有効で、毎時 0 分（`0 * * * *`）に調べる。

![ホストにあるイメージとレジストリのイメージの digest を比べる。違えば更新あり。ホストで docker pull すると、更新なしと出る](../images/updates-detect.svg)

![Settings の自動化。画像更新監視ツールは有効で、自動アップデートは無効](../images/screen-settings-updates.png)

手で調べるには、Updates の画面の「Check Updates」か、CLI の `arcane-cli images updates check` を使う。レジストリには[「プライベートレジストリの資格情報を預ける」](../images/README.md#プライベートレジストリの資格情報を預ける)で登録した資格情報が使われる。

```console
$ arcane-cli images updates check localhost:5000/acme/web:1 --agent 0

  Image Update Status
  Image              localhost:5000/acme/web:1
  Has Update         false
  Check Time         2026-12-09 23:48:42.80908156 +0000 UTC
  Response Time      15ms
$ arcane-cli images updates check localhost:5000/acme/web:1 --agent 0

  Image Update Status
  Image              localhost:5000/acme/web:1
  Has Update         true
  Update Type        digest
  Current Version    1
  Latest Version     sha256:46a74cca907e
  Check Time         2026-12-09 23:48:43.305693492 +0000 UTC
  Response Time      15ms
```

2 回目の前に、同じタグ `1` に新しいイメージを push した。タグは変わっていないが、digest が変わったので、更新ありと出る。`Update Type` の `digest` はこのように、同じタグの中身が入れ替わったことを表す。

画面では Updates に、更新のあるコンテナが並ぶ。

![Updates の画面。web のコンテナに、現在と最新の digest が出ている](../images/screen-updates.png)

動いているコンテナが古いままでも、ホストでそのタグを `docker pull` して取得済みであれば、更新なしと出る。この状態で試すと、コンテナは古いイメージのままなのに、`Has Update` は `false` で、Updates にも載らなかった。Arcane はホストにそのタグで入っているイメージとレジストリを比べるからである。更新の反映はホストの `docker pull` ではなく、Arcane の操作で行う。Arcane の操作なら、イメージの取得とコンテナの作り直しが一度に済む。

## 手で反映する

Updates の画面で、コンテナの行の「Update」を押すか、右上の「すべて更新」を押す。CLI では `arcane-cli containers update` である。

```console
$ curl -s localhost:8400 | head -n 1
<!DOCTYPE html>
$ arcane-cli containers update web --agent 0

  ✓ Container web updated successfully
$ curl -s localhost:8400
v2
$ docker ps --format '{{.Names}} {{.Ports}}' --filter name='^web$'
web 0.0.0.0:8400->80/tcp, [::]:8400->80/tcp
```

更新の前は HTML のページ（先頭行が `<!DOCTYPE html>`）だったものが、更新後は新しいイメージの `v2` に変わった。コンテナは作り直されたが、ポートは元のままである。Updates の「Projects」のタブに Compose のプロジェクトの更新が並ぶことは、動かして確かめていない。

## 決まった時刻に自動で反映する

Settings の「自動化」で「自動アップデート」を有効にすると、決まったスケジュールで、更新のあるコンテナを自動で更新する。既定では無効で、スケジュールは毎日 0 時（`0 0 * * *`）である。更新の有無は「画像更新監視ツール」が調べるので、こちらも有効にしておく。

どのコンテナを自動更新の対象にするかは、コンテナごとのスイッチで決める。コンテナの詳細の「Overview」にある「自動更新」のスイッチで、既定は有効である。CLI では `arcane-cli containers auto-update` で切り替える。

スケジュールを毎分に変え、スイッチを切ったコンテナと入れたコンテナで、更新の有無を比べた。新しいイメージを push して更新を検出させ、1 分ほど待った。

```console
$ arcane-cli settings set autoUpdateInterval '* * * * *' --agent 0

  ✓ Settings updated successfully
$ arcane-cli settings set autoUpdate true --agent 0

  ✓ Settings updated successfully
$ arcane-cli containers auto-update web --enabled=false --agent 0

  ✓ Auto-update disabled for container web
$ curl -s localhost:8400
v2
```

スイッチを切ったコンテナは、1 分ほど待っても更新されなかった。入れると、次の回で更新された。

```console
$ arcane-cli containers auto-update web --enabled=true --agent 0

  ✓ Auto-update enabled for container web
$ curl -s localhost:8400
v3
$ arcane-cli updater history --agent 0 -n 3

┌──────────┬───────────┬─────────┬─────────┬──────────────────┐
│ RESOURCE │ TYPE      │ STATUS  │ APPLIED │ STARTED          │
├──────────┼───────────┼─────────┼─────────┼──────────────────┤
│ web      │ container │ updated │ true    │ 2026-12-09 23:50 │
└──────────┴───────────┴─────────┴─────────┴──────────────────┘

Total: 1 history entries
```

履歴の「updated」の行がスイッチを入れてから更新した回である。スイッチを切っていたあいだの回が履歴に残るかどうかは、確かめていない。Event Log にも「Auto-update: container web」と記録される。

### `arcane-cli updater run`: 手動の実行はスイッチを無視する

`arcane-cli updater run` はいますぐ更新を実行する。この手動の実行はコンテナごとのスイッチを見ない。スイッチを切ったコンテナも、更新する。

```console
$ arcane-cli containers auto-update web --enabled=false --agent 0

  ✓ Auto-update disabled for container web
$ arcane-cli updater run --agent 0

  Updater Results
  Checked            1
  Updated            1
  Skipped            0
  Failed             0
  Duration           444.852632ms
$ curl -s localhost:8400
v4
```

`Updated 1` と出て、切っていたはずのコンテナが `v4` に更新された。確かめたのは、スイッチを切ったコンテナを `updater run` が更新したことだけである。ラベルや `autoUpdateExcludedContainers` の指定がどう働くかと、Updates の「すべて更新」をスケジュール以外で実行したときの扱いは、動かして確かめていない。

## 自動更新から外す

コンテナのスイッチのほかに、ラベルでも外せる。ラベル `com.getarcaneapp.arcane.updater=false` を付けたコンテナは、自動更新の対象にならない。ラベルで決めたコンテナは、画面や CLI のスイッチでは変えられない。実行例で確かめたのは、スイッチで変えられないという応答までで、更新が見送られることは確かめていない。

```console
$ docker run -d --name web2 --label com.getarcaneapp.arcane.updater=false -p 8401:80 localhost:5000/acme/web:1
cf9f060f534b03bf2ce5501d07167c73680cf3b0bbc9464141c0dab68afab078
$ arcane-cli containers auto-update web2 --enabled=true --agent 0 2>&1 | grep -o 'Automatic updates for this container[^"]*'
Automatic updates for this container are set by its com.getarcaneapp.arcane.updater label. Change the label to change this setting.
```

Compose のプロジェクトではサービスの `labels` に同じラベルを書く。

Settings の `autoUpdateMode`（既定は `exclude`）と `autoUpdateExcludedContainers` でも、自動更新の対象を決められる。この 2 つの値の意味は動かして確かめていない。

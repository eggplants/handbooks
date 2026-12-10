# バックアップの保存先とリカバリーキー

[「ボリュームの中身を見る、守る」](../volumes/README.md)で、ボリュームのバックアップを取った。あのときの「バックアップ」のタブには、`/backups` が未設定だという警告が出ていた。バックアップを取れてはいたのに、なぜ警告なのか。バックアップが Docker のボリュームの中にしかなかったからである。置き場所を確かめる。

## 保存先を用意する

バックアップの置き場所は Arcane のコンテナの `/backups` である。ここにホストのディレクトリや名前付きボリュームをマウントしておかないと、Arcane は `arcane-backups` という名前のボリュームを作って、そこに置く。

![バックアップの置き場所。/backups にホストのディレクトリをマウントするとホストのディスクに、マウントがないと Docker のボリューム arcane-backups に置かれる。S3 互換のストレージは、保存先に加える](../images/backups-where.svg)

```console
$ arcane-cli volumes backups create appdata --agent 0

  ✓ Backup started for volume appdata
  ID                 appdata-1796861416328511962-14316d4f
  Status             running
  Destination        local
$ docker volume ls --format '{{.Name}}' | grep backups
arcane-backups
```

バックアップは Docker の管理するボリュームの中にある。Docker のデータ領域が壊れたり、ホストのディスクが故障したりすると、Arcane のデータと一緒に失われる。保存先は、ホストの別のディスクや、別のサーバーに置いたほうがよい。

Arcane の `compose.yaml` に、`/backups` へのマウントを足す。

```yaml
services:
  arcane:
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - arcane-data:/app/data
      - /home/alice/backups:/backups
```

名前付きボリュームをマウントする書き方もある。ただし、名前付きボリュームを消すと、バックアップも一緒に消える。ホストのディレクトリのほうが扱いやすい。

マウントして、Arcane のコンテナを作り直す。

```console
$ arcane-cli volumes backups create appdata --agent 0

  ✓ Backup started for volume appdata
  ID                 appdata-1796861433155205823-e0a00f69
  Status             running
  Destination        local
$ ls -l ~/backups
total 4
drwxr-xr-x    6 root     root          4096 Dec 10 00:10 volumes
$ ls ~/backups/volumes
config
data
index
keys
snapshots
```

`~/backups` の下に、`volumes` というディレクトリができた。中身は暗号化されたスナップショットの置き場所である（形式は [Rustic](https://rustic.cli.rs/) のリポジトリ）。ファイルの持ち主は `PUID` に決めたユーザーではなく、root になる。ホストから消したり、別の場所へ動かしたりするときは、root の権限が要る。

マウントは最初のバックアップを取る前に済ませておくとよい。あとから足すと、それまでに取ったバックアップは `arcane-backups` のボリュームに残ったままになる。Arcane は古いバックアップの記録を一覧に出し続けるが、新しい保存先からは見つけられない。

```console
$ arcane-cli volumes backups list appdata --agent 0

┌──────────────────────────────────────┬──────┬────────────────────────────────┬───────────┬─────────┬─────────────┬────────┐
│ ID                                   │ SIZE │ CREATED                        │ STATUS    │ TRIGGER │ DESTINATION │ FORMAT │
├──────────────────────────────────────┼──────┼────────────────────────────────┼───────────┼─────────┼─────────────┼────────┤
│ appdata-1796861433155205823-e0a00f69 │ 11 B │ 2026-12-10T00:10:33.155208833Z │ succeeded │ manual  │ local       │ rustic │
│ appdata-1796861416328511962-14316d4f │ 11 B │ 2026-12-10T00:10:16.328514653Z │ succeeded │ manual  │ local       │ rustic │
└──────────────────────────────────────┴──────┴────────────────────────────────┴───────────┴─────────┴─────────────┴────────┘
$ arcane-cli volumes backups restore appdata $(arcane-cli volumes backups list appdata --agent 0 --json | jq -r '.data[-1].id') --agent 0 --yes 2>&1 | grep -o 'recorded backup snapshot is unavailable'
recorded backup snapshot is unavailable
$ docker volume ls --format '{{.Name}}' | grep backups
arcane-backups
```

マウントの前に取ったバックアップ（一覧の下のほう）を戻そうとすると、`recorded backup snapshot is unavailable` で断られた。バックアップの実体は `arcane-backups` のボリュームに残っているのに、Arcane は新しい保存先だけを見る。マウントを足したあとで、古いバックアップを戻す方法は、この本では確かめていない。

## リカバリーキー

Arcane のバックアップはリカバリーキー（画面の訳は「復旧キー」）で暗号化される。キーがなければ、バックアップを復元できない。ボリュームのバックアップはキーを決める前にも取れた。ドキュメントによれば、そのときは `ARCANE_ENCRYPTION_KEY` から作ったパスワードで暗号化され、キーを決めると、新しいキーへの移行が試みられる。移行が済んだと確かめるまでは、元の `ARCANE_ENCRYPTION_KEY` を手元に残しておく。この移行は動かして確かめていない。

「システム」の下の「バックアップ」には、キーを決めるまで次の案内が出る。「システムのバックアップを作成する前に、リカバリーキーを設定してください。」

![バックアップの画面。リカバリーキーの設定を促す案内と、取ったバックアップの一覧](../images/screen-backups.png)

キーを作る。`--save` を付けると、作ったキーを Arcane に保存する。

```console
$ arcane-cli admin backups recovery generate --save --agent 0 | tee ~/recovery-out

  Generated Recovery Key
QBXTUX-X37CMW-NDJMVR-XA4ZIH-RCGR2Z-RYXG2S-NGS4YX-A3ZYEM

  ✓ Recovery key stored on the server

  Store this recovery key somewhere safe. Backups encrypted with it cannot be restored without it.
```

6 文字ずつ 8 組の、48 文字のキーが表示された。表示されたキーは `~/recovery-key` に写した。この例のキーは検証用の使い捨てで、本物のキーは Arcane の外の、安全な場所に控える。キーを失うと、バックアップは二度と開けない。Arcane に保存したキーは、スケジュールで動くバックアップが使う。

画面では案内の「復旧キーの設定」から、同じことができる。別の Arcane で作ったキーは、「アクション」の「復旧キーのインポート」で取り込む。

### キーを替えるとき

キーを作り直すと、Arcane は、すでに取ったバックアップの暗号化も、新しいキーに付け替える。付け替えのあとは古いキーでは開けなくなる。次の例では、作り直す前のキーが `~/recovery-key` に、作り直したあとのキーが `~/recovery-out` にある。

```console
$ arcane-cli admin backups create --agent 0 > /dev/null
$ arcane-cli admin backups recovery generate --save --agent 0 | tee ~/recovery-out

  Generated Recovery Key
BN26G7-YMEZM5-6ZLV7S-U5YSJV-32AYJ5-V7CRNX-AIUUDD-MHOC27

  ✓ Recovery key stored on the server

  Store this recovery key somewhere safe. Backups encrypted with it cannot be restored without it.
$ arcane-cli admin backups discover --local --recovery-key "$(cat ~/recovery-key)" --agent 0 2>&1 | grep -o 'failed to open system recovery repository'
failed to open system recovery repository
$ arcane-cli admin backups discover --local --recovery-key "$(grep -oE '[A-Za-z0-9]{6}(-[A-Za-z0-9]{6}){7}' ~/recovery-out)" --agent 0

  ✓ Discovered 0 backup(s)
```

最初のキーで保存先を開こうとすると、`failed to open system recovery repository` で失敗した。新しいキーなら開けた（`discover` は保存先にあって Arcane の記録にないバックアップを記録に加えるコマンドで、`0` は加えるものがなかったことを表す）。キーを作り直す前にコピーして持ち出したバックアップは、古いキーで暗号化されたままなので、古いキーも控えておく。

付け替えの対象になるのは、Arcane の記録に残っているバックアップだけである。バックアップの記録を全部消してから、キーを作り直すと、付け替えは行われない。保存先のリポジトリは、古いキーのまま残り、新しいキーで取ろうとしたバックアップは、失敗する。

```console
$ for b in $(arcane-cli admin backups list --agent 0 --json | jq -r '.data[].id'); do arcane-cli admin backups delete $b --agent 0 --yes > /dev/null; done
$ arcane-cli admin backups recovery generate --save --agent 0 > /dev/null 2>&1
$ arcane-cli admin backups create --agent 0 > /dev/null
$ arcane-cli admin backups list --agent 0 --json | jq -r '.data[0] | [.status, (.error | capture("(?<m>No suitable key found for the given password)").m)] | @tsv'
failed	No suitable key found for the given password
```

`No suitable key found for the given password` と出て、新しいバックアップは `failed` になった。この状態になったら、ホストの `~/backups/system-recovery` を消して、取り直す。ファイルの持ち主が root なので、ここでは Docker を使って消した。リポジトリごと消えるので、古いバックアップは失われる。

```console
$ docker run --rm -v /home/alice/backups:/b alpine rm -rf /b/system-recovery
$ arcane-cli admin backups create --agent 0 > /dev/null
$ arcane-cli admin backups list --agent 0 --json | jq -r '.data[0] | [.status, .size] | @tsv'
succeeded	5071121
```

キーだけを替えたいときは、バックアップを消さずに、キーを作り直す。

## S3 互換のストレージに置く

ホストが壊れても残るようにするには、S3 互換のストレージに置く。Arcane は AWS S3 のほか、S3 互換のサーバーも使える。ここでは、手元で動かした S3 互換のサーバー（Zenko CloudServer）を使い、`arcane-backups` というバケットを作っておいた。

「システム」の下の「バックアップ」で、「アクション」の「S3 保存先」から、保存先（画面の訳は「目的地」）を登録する。入力する項目は名前、エンドポイント、バケット、地域、アクセスキー ID、秘密のアクセスキー、パスプレフィックス、SSL を使うか、パス形式を使うかである。

![S3 の保存先を追加するシート。名前、エンドポイント、バケット、地域、アクセスキー、パスプレフィックス、SSL とパス形式のスイッチを入力する](../images/screen-s3-add.png)

「目的地を追加」のシートの下には「保存する前に、この接続が正常に機能することを確認してください。」とあり、「Test Connection」のボタンがある。

CLI では次のように登録する。

```console
$ arcane-cli admin backups s3 create --name offsite --endpoint http://10.89.77.2:9100 --bucket arcane-backups --region us-east-1 --access-key-id arcaneKey --secret-access-key arcaneSecret-2026 --force-path-style --use-ssl=false --prefix prod --agent 0 --yes

  ✓ S3 destination offsite created successfully

  S3 Destination Details
  ID                 a245ccbb-b6b0-4e5f-aaee-c71f6054b2a8
  Name               offsite
  Bucket             arcane-backups
  Region             us-east-1
  Endpoint           http://10.89.77.2:9100
  Prefix             prod
  Access Key ID      arcaneKey
  Secret Configured  true
  Use SSL            false
  Force Path Style   true
  Created            2026-12-10 00:11
$ arcane-cli admin backups s3 test offsite --agent 0

  ✓ S3 connection test succeeded
```

登録すると、保存先の一覧に並ぶ。

![S3 保存先の一覧。登録した offsite が並ぶ。右上の「目的地を追加」で新しい保存先を足す](../images/screen-s3-destinations.png)

`s3 test` は保存先に接続できるかを確かめる。プレフィックスの下に、`.arcane-connection-test-` で始まる名前の小さなオブジェクトを書き込み、読み出して中身を比べ、削除する（ソースで確かめた）。アクセスキーには、書き込み、読み出し、削除の権限が要る。この例では手元のサーバーに合わせて、`--force-path-style`（パススタイル）を指定した。

ボリュームのバックアップを、S3 に取る。`--destination` に `s3` を、`--s3-destination` に保存先の ID を渡す。

```console
$ arcane-cli volumes backups create appdata --destination s3 --s3-destination $(arcane-cli admin backups s3 list --agent 0 --json | jq -r '.data[0].id') --agent 0

  ✓ Backup started for volume appdata
  ID                 appdata-1796861495487142639-e9df856c
  Status             running
  Destination        s3
$ arcane-cli volumes backups list appdata --agent 0 --json | jq -r '.data[] | [.trigger, .status, .destination] | @tsv'
manual	succeeded	s3
$ curl -s --aws-sigv4 "aws:amz:us-east-1:s3" --user "arcaneKey:arcaneSecret-2026" "http://localhost:9100/arcane-backups?list-type=2" | grep -o '<Key>[^<]*</Key>' | sed 's/<[^>]*>//g' | cut -d/ -f1-2 | sort | uniq -c
    266 prod/arcane-volume-backups
```

バケットのプレフィックス `prod` の下の `arcane-volume-backups/` に、暗号化されたスナップショットのオブジェクトが並んだ（`uniq -c` の左の数が、その個数である）。保存先は `local`（ローカルだけ）、`s3`（S3 だけ）、`local_s3`（両方）から選べる。ローカルに取ったバックアップは、あとから `volumes backups upload` で S3 に上げられる。上げたものは `local_s3` になる。

```console
$ arcane-cli volumes backups create appdata --agent 0 > /dev/null
$ arcane-cli volumes backups upload $(arcane-cli volumes backups list appdata --agent 0 --json | jq -r '[.data[] | select(.destination=="local")][0].id') --s3-destination $(arcane-cli admin backups s3 list --agent 0 --json | jq -r '.data[0].id') --agent 0

  ✓ Backup appdata-1796861507739738597-685d0611 uploaded to S3 successfully
$ arcane-cli volumes backups list appdata --agent 0 --json | jq -r '.data[] | [.trigger, .destination] | @tsv'
manual	local_s3
manual	s3
```

システムのバックアップも `--s3-destination` で S3 に取れる。ローカルにも残すなら、`--local` を付ける。次の一覧に出るのは、この節で取ったものだけである。それまでのバックアップは消してから試した。

```console
$ arcane-cli admin backups create --s3-destination $(arcane-cli admin backups s3 list --agent 0 --json | jq -r '.data[0].id') --local --agent 0 > /dev/null
$ arcane-cli admin backups list --agent 0 --json | jq -r '.data[] | [.trigger, .destination, .status] | @tsv'
manual	local_s3	succeeded
```

マネージャーで登録した S3 の保存先は、リモートのエージェントにも同期される（ソースで確かめた）。残っているバックアップや有効なスケジュールが使っている保存先は、削除できない。

マネージャーで取ったシステムのバックアップを S3 に置くと、エージェントにも同じ ID のバックアップの記録が作られ、S3 に置かれる。エージェント側の記録が docker02 に残っているあいだは、保存先を消そうとすると、`S3 destination is in use: still referenced by environment docker02` の 409 で断られた。エージェント側の記録は CLI の `admin backups delete` では消せない。`--agent` に何を渡しても、`--agent 0` の記録を指すからである。API の `DELETE /api/agents/<エージェントの ID>/backups/<バックアップの ID>`（本体は `{}`）で消すと、保存先も消せた。

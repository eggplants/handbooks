# 未使用のものを消す

ホストの `/var/lib/docker` が思ったより大きくなっている。大きくなる原因の多くは、プロジェクトを作り直すたびに取り残された、使われていないイメージである。Arcane はこの掃除を「剪定」（prune）と呼ぶ。消す対象と範囲を決める入口は、画面に 2 つと、Settings の定期的な剪定である。

## イメージだけを消す

Images の画面で、右上の「アクション」から「Prune Unused」を選ぶと、イメージだけを対象にしたダイアログが開く。

![Prune Unused Images のダイアログ。Dangling Only、All Unused、より古いの 3 つから選ぶ](../images/screen-prune-images.png)

選べる範囲は次の 3 つで、初期値は「Dangling Only」である。どれを選んでも、コンテナから参照されているイメージは消えない。ダイアログの説明にあるとおり、この操作は登録しているすべてのエージェントで動く。

| 範囲 | 消すもの |
|---|---|
| Dangling Only | タグのない（`<none>` の）イメージ |
| All Unused | コンテナから参照されていないイメージすべて |
| より古い | 指定した期間より古いイメージ |

CLI の `arcane-cli images prune` は `--dangling` を付けたときだけタグのないイメージに限る。付けなければ、未使用のイメージをすべて消す。画面の初期値とは逆なので、気をつける。

```console
$ arcane-cli images list --agent 0 --json | jq -r '.data[] | select(.inUse | not) | [.repo, .tag] | @tsv'
<none>	<none>
alpine	3.20
busybox	1.36
ghcr.io/getarcaneapp/tools	latest
postgres	19-alpine
$ arcane-cli images prune --dangling --agent 0 --yes

  ✓ Pruned 4 images, reclaimed 12.2 KiB
$ arcane-cli images prune --agent 0 --yes

  ✓ Pruned 13 images, reclaimed 651.7 MiB
$ arcane-cli images list --agent 0 --json | jq -r '.data[] | [.repo, .tag, .inUse] | @tsv'
ghcr.io/getarcaneapp/manager	v3.2.1	true
gitea/gitea	1-rootless	true
nginx	alpine	true
python	3-alpine	true
redis	alpine	true
registry	2	true
zenko/cloudserver	latest	true
```

一覧の先頭の `<none>` がタグのないイメージである。`--dangling` を付けると、これだけが消えた。`--dangling` を外すと、使われていない 4 つのイメージ（`alpine:3.20`、`busybox:1.36`、`tools:latest`、`postgres:19-alpine`）が消えて、使用中のイメージだけが残った。「Pruned 4 images」と「Pruned 13 images」の数は消したイメージの数ではない。CLI は Docker が返す削除の記録の件数をそのまま表示する（ソースで確かめた）。記録にはタグを外した行と、イメージや層を消した行が別々に入るので、数はイメージの数より多くなる。

## システム全体を一度に消す

イメージのほかに、停止したコンテナ、使われていないネットワーク、ボリューム、ビルドのキャッシュも、まとめて消したいことがある。ダッシュボードの「剪定」のボタンが、その入口になる。

![Confirm System Prune のダイアログ。コンテナ、イメージ、ネットワーク、ボリューム、ビルドキャッシュのそれぞれで範囲を選ぶ](../images/screen-prune-system.png)

項目ごとに、消す範囲を選ぶ。

| 項目 | 選べる範囲 | 初期値 |
|---|---|---|
| Containers | None、Stopped Containers、より古い | Stopped Containers |
| Images | None、Dangling Only、All Unused、より古い | Dangling Only |
| Networks | None、Unused Networks、より古い | Unused Networks |
| Volumes | None、匿名のみ、All Unused | None |
| Build Cache | None、未使用のみ、すべてのキャッシュ、より古い | None |

初期値のまま実行すると、停止しているコンテナはすべて消える。一時的に止めているだけのコンテナも例外ではない。ボリュームは初期値では消えない。データが入っているので、「All Unused」を選ぶのは、中身を確かめてからにする。ダイアログの上の「エージェント」の欄で、実行するホストを選べる。

CLI の `arcane-cli system prune` には範囲を選ぶフラグがない。停止したコンテナ、タグのないイメージ、使われていないネットワークを消し、ボリュームとビルドのキャッシュには手を付けない（ソースで確かめた）。

```console
$ arcane-cli system prune --agent 0 --yes

  System Prune Results
  Space Reclaimed    0 B
$ docker ps -a --format '{{.Names}}' | grep stopped-one; docker network ls --format '{{.Name}}' | grep idle; docker volume ls --format '{{.Name}}' | grep idle
idle-vol
```

停止していたコンテナ `stopped-one` と、使われていないネットワーク `idle-net` は消えた。ボリューム `idle-vol` だけが残っている。`Space Reclaimed` は 0 B だが、コンテナとネットワークは消えている。この数字は消えたものの有無の目安にならない。

## 決まった時刻に消す

剪定を、手で押さずに回すこともできる。この機能は動かして確かめていない。Settings の「自動化」にある「定期的な剪定」を有効にすると、決まったスケジュールで、使われていないコンテナ、イメージ、ボリューム、ネットワーク、ビルドのキャッシュを、項目ごとの範囲で消す。既定では無効で、スケジュールは毎日 0 時（`0 0 * * *`）である。

![Settings の自動化。定期的な剪定のスイッチが、既定では切れている](../images/screen-settings-automations.png)

消す範囲は、Settings の `pruneContainerMode`、`pruneImageMode`、`pruneVolumeMode`、`pruneNetworkMode`、`pruneBuildCacheMode` で決まる。値はダイアログの範囲に対応する。ボリュームとビルドのキャッシュの初期値は、ダイアログと同じく None のはずである。ボリュームの範囲を広げるときは、`pruneVolumeMode` に何を決めているかを、有効にする前に確かめる。

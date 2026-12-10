# ボリュームの中身を見る、守る

`appdata` という名前付きボリュームに、アプリケーションのデータが入っている。ファイルの中身を確かめたい。ホストでは、ボリュームの実体が `/var/lib/docker/volumes/appdata/_data` にあるが、Docker のデータ領域を直接開くのは気が進まない。コンテナに入って確かめる手もあるが、そのコンテナが動いているとは限らない。Arcane の Volumes の画面には、ボリュームの中を見る、書き換える、バックアップする、戻す、という操作がそろっている。

## ボリュームの一覧と詳細

サイドバーの Volumes を開くと、全ホストのボリュームが 1 つの表に並ぶ。コンテナの一覧と同じで、「エージェント」の列と、「Status」（使用中か）、サイズ、作成した日時が出る。`notes_notes_data` のように、同じ名前のボリュームが 2 つのホストにあれば、行も 2 つ出る。

![Volumes の一覧。エージェントの列があり、docker01 と docker02 のボリュームが並ぶ](../images/screen-volumes-list.png)

名前を押すと詳細の画面に移る。タブは「Overview」「ワークスペース」「バックアップ」の 3 つである。「Overview」にはドライバー、スコープ、作成した日時、ホストでのマウントポイントと、そのボリュームを使っているコンテナが出る。

## ワークスペース: 中のファイルを見て書き換える

「ワークスペース」のタブには、ボリュームの中のファイルがツリーで出る。ファイルを選ぶと、エディターで開く。右上のボタンで、ファイルとフォルダーを作ったり、ファイルをアップロードしたりできる。

![appdata のワークスペース。logs のフォルダーと hello.txt がツリーに出ている](../images/screen-volume-workspace.png)

CLI にも、同じ操作がある。

```console
$ arcane-cli volumes workspace appdata

┌───────────┬──────┬──────┬──────────────────────┐
│ PATH      │ TYPE │ SIZE │ MODIFIED             │
├───────────┼──────┼──────┼──────────────────────┤
│ logs      │ dir  │      │ 2026-12-09T23:47:46Z │
│ hello.txt │ file │ 19 B │ 2026-12-09T23:47:46Z │
└───────────┴──────┴──────┴──────────────────────┘
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes workspace cat appdata hello.txt
hello from appdata
Selected volume: appdata — docker01 (0)
$ echo 'new file' > note.txt
$ arcane-cli volumes workspace put appdata note.txt notes/note.txt --yes

  ✓ File notes/note.txt written to volume appdata
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes workspace appdata notes

┌────────────────┬──────┬──────┬──────────────────────┐
│ PATH           │ TYPE │ SIZE │ MODIFIED             │
├────────────────┼──────┼──────┼──────────────────────┤
│ notes/note.txt │ file │ 9 B  │ 2026-12-09T23:47:47Z │
└────────────────┴──────┴──────┴──────────────────────┘
Selected volume: appdata — docker01 (0)
```

`put` は確認を求めるので、`--yes` で省く。`workspace` のサブコマンド（`cat`、`put`）は、ボリューム名の前に置く。一度に出せるファイルの数は Settings の `volumeWorkspaceMaxEntries`（既定は 10000）、エディターで開けるファイルの大きさは `volumeWorkspaceMaxFileSizeMb`（既定は 10 MB）で決まる。既定の値はソースで確かめた。

### 見るためのコンテナが残る

ボリュームの中を見るために、Arcane は `ghcr.io/getarcaneapp/tools` のイメージから、ボリュームをマウントしたヘルパーのコンテナを動かす。名前は `frosty_hypatia` のようにランダムである。

```console
$ docker ps --filter ancestor=ghcr.io/getarcaneapp/tools --format '{{.Names}}\t{{.Status}}'
frosty_hypatia	Up Less than a second
$ docker volume rm appdata
Error response from daemon: remove appdata: volume is in use - [88ee3055b209d9df66819ccb4bee98791882cfc094814a7d05a2b78822cea4fc]
```

操作が終わっても、このコンテナはすぐには消えず、詳細の画面で「Containers Using This Volume」に出る。そのため、ホストで `docker volume rm` すると、「volume is in use」で断られる。ヘルパーは最後に使われてから 10 分（Settings の `volumeHelperIdleTimeout`）たつと、5 分おきの掃除で消える（どちらもソースで確かめた）。待てないときは、Arcane に消してもらう。`arcane-cli volumes delete` はヘルパーを先に片づけてから、ボリュームを消す。

## 名前を変える

Docker には、ボリュームの名前を変える操作がない。Arcane の `volumes rename` は中身を新しい名前のボリュームに移す。

```console
$ docker run --rm -v tmpvol:/data alpine:3.20 sh -c 'echo keep > /data/f.txt'
$ arcane-cli volumes rename tmpvol tmpvol2 --yes

  ✓ Volume tmpvol renamed to tmpvol2
Selected volume: tmpvol — docker01 (0)
$ arcane-cli volumes workspace cat tmpvol2 f.txt
keep
Selected volume: tmpvol2 — docker01 (0)
$ docker volume ls --format '{{.Name}}' | grep tmpvol
tmpvol2
```

`tmpvol2` に中身がそのまま移り、`tmpvol` は消えた。名前を変えられるのは、使っているコンテナがないボリュームだけである。コンテナが使っていると、「source volume is still attached to 1 container(s)」の 409 で断られた。中を見るためのヘルパーは、Arcane が先に止める。プロジェクトの `compose.yaml` が古い名前を指しているなら、名前を変えたあとで、`compose.yaml` も直す。

## バックアップして戻す

「バックアップ」のタブで「バックアップを作成」を押すか、CLI で `volumes backups create` を実行する。バックアップは非同期に進み、状態は「running」から「succeeded」に変わる。

```console
$ arcane-cli volumes backups create appdata

  ✓ Backup started for volume appdata
  ID                 appdata-1796860068321847111-e2e9d2be
  Status             running
  Destination        local
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes backups list appdata

┌──────────────────────────────────────┬──────┬───────────────────────────────┬───────────┬─────────┬─────────────┬────────┐
│ ID                                   │ SIZE │ CREATED                       │ STATUS    │ TRIGGER │ DESTINATION │ FORMAT │
├──────────────────────────────────────┼──────┼───────────────────────────────┼───────────┼─────────┼─────────────┼────────┤
│ appdata-1796860068321847111-e2e9d2be │ 34 B │ 2026-12-09T23:47:48.32184968Z │ succeeded │ manual  │ local       │ rustic │
└──────────────────────────────────────┴──────┴───────────────────────────────┴───────────┴─────────┴─────────────┴────────┘
Selected volume: appdata — docker01 (0)

  No volume is mounted at /backups in the Arcane container. Backups will only live inside Docker unless you mount a host path.
$ arcane-cli volumes backups files $(arcane-cli volumes backups list appdata --json | jq -r '.data[0].id')
hello.txt
logs
logs/app.log
notes
notes/note.txt
Selected volume: appdata — docker01 (0)
Selected backup: appdata (appdata-1796860068321847111-e2e9d2be) — docker01 (0)
```

`backups files` はバックアップに入っているファイルの一覧を出す。バックアップの形式は `rustic` で、暗号化されたスナップショットである。保存先は、`local` が Arcane のコンテナの `/backups` で、S3 互換のバケットも選べる。ここでは、`/backups` にホストのディレクトリをマウントしていない。「バックアップ」のタブに警告が出ているのは、そのためである。

![appdata のバックアップのタブ。リカバリーキーとマウントの警告が出ている](../images/screen-volume-backups.png)

警告のとおり、マウントのないバックアップは、Docker のボリューム（`arcane-backups`）の中にしかなく、ホストのディレクトリには出ない。保存先の準備、リカバリーキー、決まった時刻に自動で取る設定は、[「バックアップの保存先とリカバリーキー」](../backups/README.md)で説明する。

ボリュームを壊して、戻す。

```console
$ docker run --rm -v appdata:/data alpine:3.20 sh -c 'rm -rf /data/logs; echo broken > /data/hello.txt'
$ arcane-cli volumes workspace cat appdata hello.txt
broken
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes backups restore appdata $(arcane-cli volumes backups list appdata --json | jq -r '.data[] | select(.trigger == "manual") | .id') --yes

  ✓ Restore of volume appdata from backup appdata-1796860068321847111-e2e9d2be initiated
Selected volume: appdata — docker01 (0)
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes workspace cat appdata hello.txt
hello from appdata
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes workspace appdata

┌───────────┬──────┬──────┬──────────────────────┐
│ PATH      │ TYPE │ SIZE │ MODIFIED             │
├───────────┼──────┼──────┼──────────────────────┤
│ logs      │ dir  │      │ 2026-12-09T23:47:46Z │
│ notes     │ dir  │      │ 2026-12-09T23:47:47Z │
│ hello.txt │ file │ 19 B │ 2026-12-09T23:47:46Z │
└───────────┴──────┴──────┴──────────────────────┘
Selected volume: appdata — docker01 (0)
```

`hello.txt` も `logs` もバックアップを取った時点に戻った。復元の前にはいまの状態を自動でバックアップする。一覧の「トリガー」の列で、手で取ったものは「マニュアル」（CLI では `manual`）、復元の前に自動で取ったものは「復元前の安全対策」（`safety`）と区別される。

```console
$ arcane-cli volumes backups list appdata --json | jq -r '.data[] | [.trigger, .size] | @tsv'
safety	16
manual	34
Selected volume: appdata — docker01 (0)
```

復元を間違えたときは、直前の `safety` のバックアップから戻せるはずである。この戻す操作は動かして確かめていない。

### 一部のファイルだけ戻す

`--path` を付けると、指定したパスだけを戻す。

```console
$ docker run --rm -v appdata:/data alpine:3.20 sh -c 'rm -rf /data/logs; echo broken > /data/hello.txt'
$ arcane-cli volumes backups restore appdata $(arcane-cli volumes backups list appdata --json | jq -r '.data[] | select(.trigger == "manual") | .id') --path hello.txt --yes

  ✓ Restore of 1 path(s) into volume appdata initiated
Selected volume: appdata — docker01 (0)
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes workspace cat appdata hello.txt
hello from appdata
Selected volume: appdata — docker01 (0)
$ arcane-cli volumes workspace appdata

┌───────────┬──────┬──────┬──────────────────────┐
│ PATH      │ TYPE │ SIZE │ MODIFIED             │
├───────────┼──────┼──────┼──────────────────────┤
│ notes     │ dir  │      │ 2026-12-09T23:47:47Z │
│ hello.txt │ file │ 19 B │ 2026-12-09T23:47:46Z │
└───────────┴──────┴──────┴──────────────────────┘
Selected volume: appdata — docker01 (0)
```

`hello.txt` だけが戻り、消した `logs` は消えたままである。

### 復元のあいだのコンテナ

ボリュームを使っているコンテナがあれば、Arcane はそのコンテナを止めてから復元し、終わったら起動し直す。復元の前後で、コンテナの `StartedAt` が変わっていた。コンテナの中のプロセスはいったん止まる。

```console
$ docker run -d --name usevol -v appdata:/data alpine:3.20 sleep 600
99ad35fe13c380e2f3e5fbcfb6d66b3380d40d2c09e9892a2c43c25559191af9
$ docker inspect usevol --format '{{.State.StartedAt}}'
2026-12-09T23:48:14.046080541Z
$ arcane-cli volumes backups restore appdata $(arcane-cli volumes backups list appdata --json | jq -r '.data[] | select(.trigger == "manual") | .id') --yes

  ✓ Restore of volume appdata from backup appdata-1796860068321847111-e2e9d2be initiated
Selected volume: appdata — docker01 (0)
Selected volume: appdata — docker01 (0)
$ docker inspect usevol --format '{{.State.Status}} {{.State.StartedAt}}'
running 2026-12-09T23:48:26.922487723Z
```

## 使われていないボリュームを消す

`volumes prune` はどのコンテナにも使われていない匿名のボリュームを消す。ソースでは Docker の prune に `all` を渡していないので、名前付きのボリュームは対象にならない。動かして確かめてはいない。ボリュームにはデータが入っていて、消した中身は戻らない。消す前に、`volumes list` で名前を確かめる。次の一覧は CLI が 1 回に返す 20 件までである。ここに出ているのは名前が 64 桁の 16 進数の匿名ボリュームで、`appdata` などの名前付きボリュームは入っていない。右端の `true` がコンテナに使われているボリュームである。

```console
$ arcane-cli volumes list --agent 0 --json | jq -r '.data[] | [.name, .inUse] | @tsv'
02719c018f8b91c53d054fe3f907105175a8e613d479e9981abe39eead7c1137	false
02d36cd82c88eda95d24008448a2385b9dedcd21ab9090bdc6a1354f81373524	false
034fcbe039fd0435acda0c40de1de86dd2ebcae457b0ac37ae64b613d9ef92ab	false
087375dadeb6cdc85519ac259c31a3e540bc679ad5dbba58e70bf2dc34b3bef8	false
0883e0cbca7b46e49eee006835da359d36b295b59e2c5f7c580c931e4c2144ae	false
0946c8e98d36ed1fe4fea9e84f4fdc40833a1a6cd29d837d1261acc8c82c639e	false
0b6592eecb57d41b1d61b4af65e28011516f22b294df25a6d0353785a39ae89d	false
0c46b81e2cd7fdd878a6dfe7b0150adf80ca57a7b19f1cd6fdb0b472771dc912	false
0ef0585dcb98eef77f4705e748da275da600376dfd6296aa7e5d7a3271959346	false
12f0bb468e15e125af18f255b0c2b22ea6e01abbb1198ca54fb2ccb50bc054c3	true
18c75712e350bd9f8dcc9bbf89e978d78cd0ccf48fcc17df283914f26d63ac15	false
1aeeaae33ed97e8b286641990dd8eb198fc640f216b0279250474cf54fc4edf2	false
20c6d04025fad0eba94928cf3e89cd863ecf0e212f4a08e02a08598595058b3a	false
264ac3c22e4a89f54508329076f5426887b72f14228c70bdade5fcb938bcecaf	false
28a38b1d3695fe57b687919f2d8b75223a37b26098148a76a47f6a34248f2d6e	false
29a9051919f875116e269cdb645be0980b5d127ce0a9184b609a30b68a6e9d5b	false
2a0dac3a7624e3c333dc96d010fbf17492d136e76978db8526b7a802cd3be581	false
2af39990839841e47b38752a4c7466cf61a154220f65b4eeadc5cd0db69ac91a	false
2ba2e0c0efdc4b014e545cbeac42e13aa90723068520f54c5d3786e6f4b6984b	false
2ebd93dc80f11df622b6240a966c821227097ac69f96ce3215b70f4d9eeb1065	false
```

`volumes prune` はヘルパーのコンテナを先に片づけてから、使われていないボリュームを調べる（ソースで確かめた）。ここでは動かさない。

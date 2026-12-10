# 別のホストへ移す、書き出す

docker01 で動かしていたノートの配信サービス `notes` を、docker02 に移したい。コンテナの設定だけでなく、ボリュームに入っている記事のデータもいっしょに持っていきたい。Arcane には、マネージャーが中継してホストからホストへコピーする方法と、いったんファイルに書き出す方法がある。docker02 をエージェントとして登録する手順は[「別のホストを管理する」](../agents/README.md)で説明する。ここでは登録済みとする。

## 別のホストへコピーする

`notes` は `/usr/share/nginx/html` に Compose のボリューム `notes_data` をつないだ nginx である。Docker 上の実体の名前はプロジェクト名の付いた `notes_notes_data` になる。ボリュームには `index.html` を 1 つ置いた。

```console
$ docker exec notes-web-1 sh -c 'echo "hello from docker01" > /usr/share/nginx/html/index.html'
$ curl -s localhost:8200
hello from docker01
```

画面ではプロジェクトの「アクション」のメニューや、一覧の行のメニューから、「Copy or Move」を選ぶ。CLI では `arcane-cli projects copy` である。コピー先のホストは `--to` にエージェントの ID で渡す。

```console
$ arcane-cli projects copy notes --agent 0 --to "$(arcane-cli agents list --json | jq -r '.data[]|select(.name=="docker02")|.id')" --volumes --yes | tee copy.log

  ✓ Started copy of project notes to agent 955bd902-65f3-4ec5-b656-42a7f790e624
  Activity           project-transfer-01a25d48-c591-7a32-b2f8-62cb848619ca

  Progress is in the activity log: arcane activities get project-transfer-01a25d48-c591-7a32-b2f8-62cb848619ca --agent 0
```

コマンドはすぐに戻る。実際の作業は「アクティビティ」（長い処理の記録。[「何が起きたかを調べる」](../events/README.md)）として、バックグラウンドで進む。出力の `project-transfer-…` がそのアクティビティの ID である。これを `activities get` に渡すと、進み具合を読める。

```console
$ arcane-cli activities get "$(grep -o 'project-transfer-[0-9a-f-]*' copy.log | head -n 1)" --agent 0 | tail -n 9
2026-12-10T00:09:40Z [info] Stopping the source project so its volume data is consistent
2026-12-10T00:09:40Z [info] Exporting the project and its volumes on the source environment
2026-12-10T00:09:40Z [info] Starting the source project again
2026-12-10T00:09:41Z [info] Copying the project and its volumes (1.206KiB)
2026-12-10T00:09:41Z [info] Copied the project and its volumes (1.206KiB)
2026-12-10T00:09:41Z [info] Project notes created on the target environment (stopped)
2026-12-10T00:09:41Z [info] Deploying the project on the target environment
2026-12-10T00:09:42Z [success] Project copied to environment 955bd902-65f3-4ec5-b656-42a7f790e624 as notes; 1 volume(s) copied; target running; source running
2026-12-10T00:09:42Z [success] Project copied to environment 955bd902-65f3-4ec5-b656-42a7f790e624 as notes; 1 volume(s) copied; target running; source running
```

記録を読むと、コピー元のプロジェクトを止めてボリュームを書き出し、元のプロジェクトを起動し直してから、コピー先で作って起動している。`--volumes` を付けると、ボリュームの中身を一貫した状態で写すために、書き出しのあいだだけ元のプロジェクトを止める。

コピー先の docker02 で確かめる。

```console
$ docker ps --format 'table {{.Names}}\t{{.Ports}}'
NAMES                PORTS
notes-web-1          0.0.0.0:8200->80/tcp, [::]:8200->80/tcp
optimistic_feynman
arcane-agent
$ curl -s localhost:8200
hello from docker01
```

docker01 で書いた `index.html` が docker02 のボリュームにそのまま入っている。`optimistic_feynman` は Arcane が作ったヘルパーのコンテナである（あとの節で説明する）。

コピー先に、同じ名前のプロジェクトや、同じ名前のボリュームがあると、実行前の検査で断られる。たとえば、すでに `notes` があるホストにコピーすると、次のように出て、何も実行されない。

```text
error: A project or Compose stack named notes already exists on the target environment.
error: Volume notes_notes_data already exists on the target environment.
project copy notes blocked by preflight checks
```

`copy` はコピー元をそのまま残す。コピー元を消して完全に移したいときは `arcane-cli projects move` を使う。`move` は動かして確かめていない。`--name` で、コピー先でのプロジェクト名を変えられる。`--start` はコピー先でプロジェクトを起動するかを決める。省くと、コピー元が動いているときだけ起動する（CLI の説明による。ここで動かしたのは、コピー元が動いていた 1 例だけである）。

## ファイルに書き出す

ホストどうしを同じマネージャーでつなげないときや、プロジェクトを手元に保管しておきたいときは、ファイルに書き出す。

```console
$ arcane-cli projects export notes ~/notes.tar.gz --agent 0 --stop --all-volumes

  ✓ Saved /home/alice/notes.tar.gz (1.2 KiB)
$ tar tzf ~/notes.tar.gz
arcane-project.json
project.tar.gz
volumes/notes_data.tar.gz
```

アーカイブはプロジェクトのファイル（`project.tar.gz`）、プロジェクトの情報（`arcane-project.json`）、ボリュームの中身（`volumes/`）でできている。`--stop` は書き出しのあいだプロジェクトを止め、終われば起動し直す。ボリュームを書き出さないときは、`--all-volumes` を付けない。一部のボリュームだけを入れるには、`--volume` にボリュームの Compose のキー（`notes_data`）を渡す。画面の「エクスポート」でも、同じ項目を選べる。

書き出したファイルは一覧の「インポート」のボタンか、CLI の `arcane-cli projects import` で取り込む。次の例では取り込む前に、コピーで作った docker02 の `notes` とボリュームを消してある。

```console
$ arcane-cli projects import ~/notes.tar.gz --agent "$(arcane-cli agents list --json | jq -r '.data[]|select(.name=="docker02")|.id')" --name notes --start

  ✓ Project notes imported and started
  ID                 6b25dc5b-eb69-4ebf-80a9-7f4d5f84865b
$ curl -s localhost:8200
hello from docker01
```

プロジェクトの名前は `--name` で決める。省いたときの名前は動かして確かめていない。取り込んだボリュームも書き出したときの中身で作られる。

## ボリュームの中身を見るためのコンテナ

ボリュームを写すと、移した先のホストに、`ghcr.io/getarcaneapp/tools` というイメージのコンテナが見つかることがある。`sleep infinity` で動き続けている。これは、Arcane がボリュームの中身を読み書きするために作るヘルパーで、`com.getarcaneapp.volume-helper` というラベルが付いている。Arcane の Containers の一覧には出ない。`docker ps` には出るが、消す必要はない。使われなくなって 10 分たつと Arcane が片づける（[「ボリュームの中身を見る、守る」](../volumes/README.md)）。

```console
$ docker ps --filter label=com.getarcaneapp.volume-helper --format '{{.Image}}\t{{.Command}}'
ghcr.io/getarcaneapp/tools:latest	"sleep infinity"
```

ヘルパーは動いているあいだボリュームをつないでいる。そのボリュームを、ホストの `docker volume rm` で消そうとすると、「volume is in use」で断られる。使っているのは、ヘルパーと、プロジェクトのコンテナである。Arcane の画面や `arcane-cli volumes delete` で消すときは、先にヘルパーのコンテナを片づけてから消そうとする。それでも、プロジェクトのコンテナが動いているあいだは、同じ理由で 409 になる。プロジェクトを `down` してから消せば、残りのコンテナもなくなる。

```console
$ docker volume rm notes_notes_data
Error response from daemon: remove notes_notes_data: volume is in use - [f77a0d3c78f6f800f70c34c29190c827228ce0096751fb17284cc31052779283, 27c1b85590d7e97eb00389bdaf2ab36cb834837f8cbc23f3fbf96d7c35306f3c]
$ arcane-cli volumes delete notes_notes_data --agent "$(arcane-cli agents list --json | jq -r '.data[]|select(.name=="docker02")|.id')" --yes

  Error
  failed to delete volume: request failed with status 409: {"$schema":"http://10.89.77.2:3552/api/api/ErrorModel.json","title":"Conflict","status":409,"detail":"Failed to delete volume: failed to remove volume: Error response from daemon: remove notes_notes_data: volume is in use - [27c1b85590d7e97eb00389bdaf2ab36cb834837f8cbc23f3fbf96d7c35306f3c]"}
$ arcane-cli projects down notes --agent "$(arcane-cli agents list --json | jq -r '.data[]|select(.name=="docker02")|.id')"

  ✓ Project notes stopped successfully
$ arcane-cli volumes delete notes_notes_data --agent "$(arcane-cli agents list --json | jq -r '.data[]|select(.name=="docker02")|.id')" --yes

  ✓ Volume notes_notes_data deleted successfully
$ docker ps -a --format '{{.Names}}'
arcane-agent
```

# データとバックアップ

ダンプと tar を採って、別のデータベースと別のディレクトリに戻し、別の ARTEX を立てた。元のパスワードでログインできた。タスクは 35 件、スキルは三つ、通信は 23 件で、元の ARTEX と同じだった。戻らなかったものが一つだけある。ログインのトークンである。バックアップがバックアップとして役に立つかどうかは、戻してみるまで分からない。この章の手順はそのリハーサルの記録である。

## 残すもの

ARTEX の状態は四つの場所に分かれている。

| 場所 | 中身 | 失うと |
|---|---|---|
| PostgreSQL | タスク、資産、所見、設定、エージェントのプロンプト、LLM のプロファイル（API キーを含む）、MCP とツール、通知のチャンネル、サーバーのログ、LLM の記録。管理者のパスワードのハッシュ（`settings` の `auth.password_hash`）も、ここにある | ほぼすべて |
| `data/`（コンテナでは `/app/data`） | タスクと会話の作業ファイル、エージェントのやり取りの記録、通信の記録（SQLite の索引と CA を含む）、所見の通信の控え、アーカイブ。中身は[「Workspace: 作業ファイルを扱う」](../system/workspace.md)にある | 作業ファイル、通信、アーカイブ |
| `skills/`（コンテナでは `/app/skills`） | 画面で作った Skills と、同梱のスキル | 自作のスキル |
| `jwt.key`（コンテナでは `/app/jwt.key`） | ログインのトークンの署名の鍵 | 全員が、ログインし直す |

`jwt.key` は、残さなくてよい。なくなれば、ARTEX が新しい鍵を作る。ほかの三つは、残す。

PostgreSQL だけでは足りない。所見や通信の控えは、データベースの行と、`data/` の中のファイルが、対になって成り立つ。通信の記録そのものはデータベースではなく、`data/traffic/_index/index.sqlite` にある。両方を、同じ時点で採る。

`skills/` は、取り方が起動の方法で変わる。公式の Compose はリポジトリの `./skills` をコンテナの `/app/skills` にマウントするので、ホスト側のディレクトリを、そのまま残せる。本書の `docker run` の例は `data/` だけをマウントした。

```console
$ docker inspect artex --format '{{range .Mounts}}{{.Destination}}{{"\n"}}{{end}}'
/app/data
```

この構成の `/app/skills` と `/app/jwt.key` はコンテナの書き込み層にあるので、コンテナを作り直す（`docker rm` して `docker run` する）と、画面で作ったスキルが消える。`skills/` も、マウントするか、`docker cp` で取り出して残す。

## 採る

ARTEX を止めてから、三つを採る。動かしたままでも、`pg_dump` は一貫した内容を採れる。しかし、`data/` のファイルは採っているあいだにも書き換わる。通信の索引の SQLite は `-wal` と `-shm` のファイルも伴う。止めておけば、データベースとファイルが、同じ時点のものになる。

```console
$ docker stop artex
artex
$ docker exec pg pg_dump -U artex -Fc artex > artex.dump
$ tar -czf data.tgz data
$ docker cp artex:/app/skills ./skills
$ docker start artex
$ wc -c artex.dump data.tgz
4493684 artex.dump
 133346 data.tgz
4627030 total
```

検証環境のデータベースは 51 のテーブルで 25 MB だった。いちばん大きいのは LLM の記録（`llm_records`）の約 8.4 MB である。`pg_dump -Fc` は、データベース全体の 25 MB を、約 4.5 MB に縮める。`data/` は、小さなタスクしか動かしていないので、tar.gz で約 130 KB だった。

Compose で動かしているなら、同じ形の操作は `docker compose stop artex`、`docker compose exec postgres pg_dump -U artex -Fc artex`、`docker compose start artex` である。本書では、Compose の構成は動かしていない。`./data` と `./skills` はホスト側のディレクトリなので、tar や `cp` で、そのまま採れる。

## 戻す

戻す先は空のデータベースと、空のディレクトリにする。元の ARTEX が動いているのと同じデータベースやディレクトリに重ねて、戻さない。

```console
$ docker exec pg psql -U artex -d postgres -c 'create database artex8'
$ docker exec -i pg pg_restore -U artex -d artex8 --no-owner < artex.dump
$ mkdir restore && tar -xzf data.tgz -C restore && cp -r skills restore/skills
$ docker run -d --name artex8 --network artex-net \
    -e ARTEX_PG_DSN='postgres://artex:change-me@pg:5432/artex8?sslmode=disable' \
    -v "$PWD/restore/data:/app/data" -v "$PWD/restore/skills:/app/skills" \
    artex:0.3.15-global.1
```

起動のログにはデータベースから、35 件のタスクを読み込んだ行が出る。署名の鍵は新しく作られる。

```console
$ docker logs artex8 2>&1 | grep -E '\[auth\]|reloaded'
2026/12/09 23:27:20 [auth] wrote new JWT key to /app/jwt.key
2026/12/09 23:27:20 [manager] reloaded 35 task(s) from PG
```

ログインは元のパスワードで通る。パスワードのハッシュはデータベースの中にあるからである。元の ARTEX で発行したトークンは、署名の鍵が違うので、`401` になる。ログインし直せばよい。

```console
$ curl -s -H "Authorization: Bearer $OLD_TOKEN" http://127.0.0.1:8787/api/tasks
{"error":"The token is invalid or has expired"}
$ curl -s -H "Authorization: Bearer $NEW_TOKEN" http://127.0.0.1:8787/api/tasks | jq '.tasks | length'
35
$ curl -s -H "Authorization: Bearer $NEW_TOKEN" http://127.0.0.1:8787/api/skills | jq -c '[.skills[].name]'
["api-recon","playwright-cli","scopesentry"]
```

実際には、戻した ARTEX のコンテナの中から、`docker exec artex8 curl …` で呼んだ。件数は、`/api/stats` の通信が 23 件、資産が 2 件、データベースの所見が 34 件で、元の ARTEX とそろった。Workspace のルートの並びも、同じだった。

戻した直後の ARTEX は、元の ARTEX と同じ状態で、同じタスクを持つ。一時停止のタスクを再開すると、同じ LLM に、同じ指示を送る。元の ARTEX が動いているなら、どちらかを止めてから、使う。

## バックアップは、秘密として扱う

ダンプと tar には、次のものがそのまま入る。

- LLM の API キーはデータベースの `llm_profiles` に、平文で入っている。検証環境の `api_key` の列は設定した文字列そのままだった。
- 管理者のパスワードは bcrypt のハッシュで入る（`$2a$10$` で始まる 60 文字）。
- MCP の `env`（`http` 型のリクエストヘッダーもここに入る）は、API が平文で返す。通知のチャンネルの秘密もデータベースに入る。
- `data/traffic/` と `data/evidence/` には、標的との通信が伏せ字なしで残る。`traffic/_ca/mitmproxy-ca.pem` には、記録用の CA の秘密鍵が入る。

バックアップは暗号化して置く。置く場所の権限を絞り、ARTEX を動かしているホストとは、別の場所にも持つ。標的の通信を含むので、依頼元との契約がデータの保管や、削除の期限を決めているなら、バックアップにも同じ規則を当てる。

## 容量と、増え続けるもの

時間がたつと自動で消える仕組みは、ソースを探した範囲では、サーバーのログ（`server_logs`）にも、LLM の記録にも見つからなかった。LLM の記録を消す処理は、すべてタスク単位で、タスクを消すとき（チェックボックスを入れたとき）、タスクをアーカイブするとき（記録はアーカイブに移る）、「LLM records」の「Delete task conversations」を押すときの三つである。増えるものは手で消す。

| 増えるもの | 消し方 |
|---|---|
| タスクの作業ファイルと、記録 | 一覧の「削除」か、「アーカイブ」（[「一時停止、再開、削除、アーカイブ」](../tasks/control.md)） |
| 通信の記録 | Traffic の「Purge all」と、ホストごとの削除（[「Traffic: 通信を記録して証拠にする」](../results/traffic.md)） |
| LLM の記録 | 「LLM records」の「Recording」をオフにすると、新しく増えない。残っている記録は、「Delete task conversations」か、タスクを消すときの「LLM request/response records」のチェックボックスで消す。会話の呼び出しの記録は、タスクに結びつかないので、どちらでも消えない（[「Tool runs と LLM records: 起きたことを後から調べる」](../results/audit.md)） |
| サーバーのログ | 画面の「Clear」は、表示を消すだけで、データベースの `server_logs` は減らない。古い行は、自分で消す（本書では、試していない）（[「Logs: サーバーのログを読む」](../system/logs.md)） |

## 知っておくこと

- 採るときは、ARTEX を止める。PostgreSQL と `data/` を、同じ時点にそろえる。
- PostgreSQL、`data/`、`skills/` の三つを残す。`jwt.key` は、なくなっても、ログインし直すだけである。
- 戻すときは、空のデータベースと、空のディレクトリに戻す。戻したら、ログインとタスクの件数を確かめる。
- バックアップには API キーも、通信も、CA の秘密鍵も入っている。暗号化し、権限を絞る。
- 更新の前にもバックアップを採る。ソフトウェアの更新はデータベースの構造を書き換えることがある（[「更新: 自己更新とロールバック」](update.md)）。

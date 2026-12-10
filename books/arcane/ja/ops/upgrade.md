# Arcane を更新する

画面の左下に、「Update available」と出た。Arcane が、自分自身の新しいバージョンが出たことを知らせている。この更新はほかのコンテナの更新と違って、動かしているマネージャーのコンテナそのものを入れ替える。入れ替えの最中は、画面が使えなくなる（長さは測っていない）。

## 更新があるかを確かめる

3.2.0 のマネージャーを、別のポート（3560）で動かして試す。`-c` はこのマネージャーを指す設定ファイルである。

```console
$ arcane-cli -c ~/old.yml version

  Arcane CLI
  Version            3.2.1
  Revision           e48ad82dc0ff0531e909bf86006a251b4112b416

  Arcane Server
  Version            v3.2.0
  Revision           09c40482a9470cff5c87978ba7400ddbf260aedd

  Download at: https://github.com/getarcaneapp/arcane/releases/tag/v3.3.0

  Update available! New version: v3.3.0
$ arcane-cli -c ~/old.yml system upgrade --check --agent 0

  Upgrade Check
  Can Upgrade        true
  Message            System can be upgraded
```

`version` は最後に新しいバージョンの案内を出す。3.3.0 は 3.2.1 より後に公開された。この本は 3.2.1 を対象にしているので、更新の例は 3.2.0 から 3.2.1 へのものにする。

`system upgrade --check` の「Can Upgrade」は、このマネージャーが自分を入れ替えられるかを表す。入れ替えには、Docker のソケットが要る。マネージャーのコンテナにソケットをマウントしていなかったり、Docker のコンテナの外で動いていたりすると、`false` になって、理由が出る（動かして確かめていない）。

## 更新を実行する

画面の「Update available」から実行するか、CLI の `system upgrade` を使う。どちらもリリースの中で最新のバージョンに入れ替える。押した時点の最新のリリースに入れ替わる。この本を書いた時点では 3.3.0 で、動かして確かめていない。この本が確かめたのは 3.2.1 までである。バージョンを決めて入れ替えたいときは、API に `targetVersion` を渡す。

```console
$ curl -s -X POST -H "X-API-Key: $(cat ~/old.key)" -H 'Content-Type: application/json' -d '{"targetVersion":"v3.2.1"}' localhost:3560/api/agents/0/system/upgrade | jq -r '.data.message'
Upgrade initiated successfully. A new container is being created and will replace this one shortly.
$ docker ps -a --filter name=arcane-old --format '{{.Names}}\t{{.Image}}\t{{.Status}}' | sed -E 's/-[0-9]{10,}//'
arcane-old	ghcr.io/getarcaneapp/manager:v3.2.1	Up Less than a second
arcane-old-upgrader	ghcr.io/getarcaneapp/manager:v3.2.1	Up 2 seconds
arcane-old-old	ghcr.io/getarcaneapp/manager:v3.2.0	Exited (0) Less than a second ago
$ arcane-cli -c ~/old.yml version | grep -E 'Server|Version'
  Version            3.2.1
  Arcane Server
  Version            v3.2.1

  Update available! New version: v3.3.0
$ docker ps -a --filter name=arcane-old --format '{{.Names}}\t{{.Image}}\t{{.Status}}'
arcane-old	ghcr.io/getarcaneapp/manager:v3.2.1	Up 30 seconds
$ arcane-cli -c ~/old.yml admin api-keys list --json | jq -r '(if type=="object" then (.data // .) else . end)[].name'
before-upgrade
Static Admin API Key
```

Arcane は新しいバージョンのイメージを取得して、そのイメージで、更新を受け持つコンテナ（`arcane-old-upgrader-…`）を起動する。このコンテナが古いマネージャーのコンテナの名前を変えて止め（`arcane-old-old-…`）、同じ名前、同じ設定のコンテナを、新しいイメージで作り直す。データのボリュームは、そのまま引き継がれる。更新の前に作っておいた API キー `before-upgrade` が、更新のあとの一覧にもある。終わると、更新を受け持つコンテナも、古いコンテナも消えて、`arcane-old` だけが残る。

![マネージャーの入れ替え。古いコンテナの名前を変えて止め、新しいイメージで同じ名前のコンテナを作る。更新を受け持つコンテナは、新しいイメージから起動する](../images/ops-upgrade.svg)

## `compose.yaml` の `image` を新しいバージョンに直す

Arcane が入れ替えるのは動いているコンテナである。Arcane の管理の外にある `compose.yaml` の `image` は書き換わらない。ここで試したとおりである。マネージャーの `compose.yaml` が Arcane の管理するプロジェクトなら、Arcane が `image` も書き換える（ソースで確かめた。動かして確かめていない）。

```console
$ grep image: ~/arcane-old/compose.yaml
    image: ghcr.io/getarcaneapp/manager:v3.2.0
$ cd ~/arcane-old && docker compose up -d
 Container arcane-old Recreate
 Container arcane-old Recreated
 Container arcane-old Starting
 Container arcane-old Started
$ docker logs arcane-old 2>&1 | grep -o 'database schema version[^"]*' | head -n 1
database schema version 128 is newer than this Arcane binary supports (target 126 for sqlite); downgrade requires ARCANE_ALLOW_DOWNGRADE=true and a database backup before startup
```

`compose.yaml` が 3.2.0 のままだと、次の `docker compose up -d` で、3.2.0 のコンテナに戻される。ところが、データベースは 3.2.1 の形式にもう移っている。3.2.0 のマネージャーは、データベースのほうが新しいと判断して、起動を断る。コンテナは起動するが、マネージャーのプロセスがすぐに終了する。繰り返し再起動するかは Compose の `restart` の設定による（動かして確かめていない）。

エラーはバックアップを取ってから `ARCANE_ALLOW_DOWNGRADE=true` を渡すよう求めている。それでも古いバージョンに戻したいときは、データベースのバックアップを取ったうえで、この環境変数を渡す（動かして確かめていない）。ふつうは、`compose.yaml` の `image` を新しいバージョンに直す。

```console
$ cd ~/arcane-old && sed -i 's#manager:v3.2.0#manager:v3.2.1#' compose.yaml && docker compose up -d
 Container arcane-old Recreate
 Container arcane-old Recreated
 Container arcane-old Starting
 Container arcane-old Started
$ arcane-cli -c ~/old.yml version | grep -E 'Server|Version'
  Version            3.2.1
  Arcane Server
  Version            v3.2.1

  Update available! New version: v3.3.0
```

## エージェントも更新する

エージェントの更新も同じしくみで、マネージャーから起動できる。`system upgrade --agent <ID>` はそのエージェントを入れ替える。`--all` を付けると、更新のあるエージェントすべてと、マネージャーを、1 つのジョブとして入れ替える。ソースでは、ジョブはエージェントを並行して先に入れ替え、あとからマネージャーを入れ替える。エージェントの 1 台が失敗しても、ほかのエージェントとマネージャーの更新は続く。進み具合は `--all --status` で見られる。どれも、動かして確かめていない。

マネージャーの更新の前にはバックアップを取っておく（[「バックアップの保存先とリカバリーキー」](../backups/README.md)）。

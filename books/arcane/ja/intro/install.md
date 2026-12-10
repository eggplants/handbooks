# Arcane の導入

Arcane の導入は暗号化キーを一つ作り、`compose.yaml` を書いて起動するだけで済む。Docker ホストに、マネージャーのコンテナを一つ増やす作業である。

## Docker Compose で動かす

### 暗号化キーを作る

マネージャーはデータベースに保存する秘密の値を、`ARCANE_ENCRYPTION_KEY` で決めた鍵で暗号化する。`ARCANE_ENVIRONMENT` の既定は `production` で、このとき、この環境変数がなければ起動しない（[「環境変数の一覧」](../appendix/env.md)）。マネージャーのイメージに、キーを作るコマンドが入っている。

```console
$ docker run --rm ghcr.io/getarcaneapp/manager:v3.2.1 ./arcane generate secret
BASE64
------
ARCANE_ENCRYPTION_KEY=3dBAq/onmbLjiXmK4Um0gOFj39V3r9i0Ec9tXKRINW0=
```

3 行目の `ARCANE_ENCRYPTION_KEY=` で始まる行がそのまま `.env` に書ける形になっている。Compose を置くディレクトリを作り、その行を `.env` に保存する。

```console
$ mkdir -p ~/arcane/projects
$ cd ~/arcane
$ docker run --rm ghcr.io/getarcaneapp/manager:v3.2.1 ./arcane generate secret | grep ^ARCANE_ENCRYPTION_KEY > .env
$ cut -c1-30 .env
ARCANE_ENCRYPTION_KEY=xD89KfnD
```

キーを失うと、暗号化された値を読めなくなる。`.env` はバックアップを取り、ほかの人に見せない場所に置く。

キーを渡さずにマネージャーを起動すると、`panic` を出して止まる。

```console
$ docker run --rm ghcr.io/getarcaneapp/manager:v3.2.1 ./arcane 2>&1 | grep panic
panic: ENCRYPTION_KEY is required outside the development environment
```

パスフレーズの形で渡すキーは 32 文字以上でなければならず、短いと設定を読む段階で止まる。

```console
$ docker run --rm -e ARCANE_ENCRYPTION_KEY=short ghcr.io/getarcaneapp/manager:v3.2.1 ./arcane 2>&1
2026/12/09 23:23:18 ERROR Failed to run Arcane error="load configuration: ARCANE_ENCRYPTION_KEY passphrase must be at least 32 characters in production (or use a hex:/base64: encoded 32-byte key)"
```

### `compose.yaml` を書く

```yaml
services:
  arcane:
    image: ghcr.io/getarcaneapp/manager:v3.2.1
    container_name: arcane
    ports:
      - "3552:3552"
    environment:
      - ARCANE_ENCRYPTION_KEY=${ARCANE_ENCRYPTION_KEY}
      - ARCANE_PROJECTS_DIRECTORY=/home/alice/arcane/projects
      - ARCANE_APP_URL=http://localhost:3552
      - PUID=1000
      - PGID=1000
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - arcane-data:/app/data
      - /home/alice/arcane/projects:/home/alice/arcane/projects
    cgroup: host
    restart: unless-stopped

volumes:
  arcane-data:
```

`${ARCANE_ENCRYPTION_KEY}` は、Compose が同じディレクトリの `.env` から読む。主な設定は次のとおりである。

| 設定 | 内容 |
|---|---|
| `image` | マネージャーのイメージ。タグは `v3.2.1` のようにバージョンを固定する。`latest` にすると、`docker compose pull` のたびにバージョンが変わる |
| `ports` | 画面と API のポート。`3552` を使う |
| `ARCANE_ENCRYPTION_KEY` | 秘密の値を暗号化する鍵 |
| `ARCANE_PROJECTS_DIRECTORY` | Compose プロジェクトを置くディレクトリ。次の節を参照 |
| `ARCANE_APP_URL` | ブラウザーで Arcane を開く URL。リバースプロキシの内側に置くときは、外から見える URL にする |
| `PUID` / `PGID` | マネージャーがファイルを作るときの持ち主。ホストで `id -u` と `id -g` が返す値にする。理由は[後の節](#puid-と-pgid-でファイルの持ち主を決める)で述べる |
| `/var/run/docker.sock` | Docker ソケット。マネージャーがこのホストの Docker を操作するために必要になる |
| `arcane-data` | マネージャーのデータ（`/app/data`）を置く名前付きボリューム |
| `cgroup: host` | マネージャーが自分のコンテナを確実に見つけられるようにする。画面からのアップグレードのように、自分自身のコンテナを操作する処理で使う |

`ARCANE_APP_URL` はパスキーの登録先、ブラウザーからの WebSocket の接続元の検査、エージェントに渡す接続先の URL に使われる（ソースで確かめた。動かして確かめたのは、エージェントの登録トークンに入る URL だけである）。OIDC のリダイレクト URI にも使われるが、リクエストのヘッダーから決まらないときの予備である（[「OIDC でシングルサインオンにする」](../access/oidc.md)）。設定しなければ、`http://localhost:` にポート番号を付けた URL になる。

### 起動して確かめる

```console
$ docker compose up -d
 Volume arcane_arcane-data Creating
 Network arcane_default Creating
 Volume arcane_arcane-data Created
 Network arcane_default Created
 Container arcane Creating
 Container arcane Created
 Container arcane Starting
 Container arcane Started
$ docker compose ps
NAME      IMAGE                                 COMMAND      SERVICE   CREATED                  STATUS                  PORTS
arcane    ghcr.io/getarcaneapp/manager:v3.2.1   "./arcane"   arcane    Less than a second ago   Up Less than a second   0.0.0.0:3552->3552/tcp, [::]:3552->3552/tcp
$ curl -s localhost:3552/api/health
{"$schema":"http://localhost:3552/api/api/schemas/HealthResponse.json","status":"UP"}
```

`UP` が返れば、マネージャーは動いている。ブラウザーで <http://localhost:3552> を開くと、ログイン画面が出る。ログインの手順は[「初回ログインと管理者パスワード」](first-login.md)で説明する。

初回の起動ではデータベースの作成と、最初の管理者の作成がログに出る。

```console
$ docker compose logs arcane | sed -n '1,14p'
arcane  | Dec 09 23:23:20.328 INF Arcane is starting... version=3.2.1
arcane  | Dec 09 23:23:20.329 INF Lowered Go GC target without a cgroup memory limit gcPercent=50
arcane  | Dec 09 23:23:20.329 INF Arcane Identity Configuration puid=1000 pgid=1000
arcane  | Dec 09 23:23:20.333 INF Resolved database migration state provider=sqlite currentVersion=0 requiredVersion=128
arcane  | Dec 09 23:23:20.406 INF Database migrations completed successfully provider=sqlite targetVersion=128
arcane  | Dec 09 23:23:20.407 INF Database initialized successfully
arcane  | Dec 09 23:23:20.413 INF Loaded environment settings count=2
arcane  | Dec 09 23:23:20.414 INF Checking for orphaned volume helper containers from previous runs
arcane  | Dec 09 23:23:20.429 INF Orphaned volume helper cleanup completed removedCount=0
arcane  | Dec 09 23:23:20.429 INF Encrypted stored sensitive settings count=0
arcane  | Dec 09 23:23:20.435 INF created local environment record id=0
arcane  | Dec 09 23:23:20.528 INF 👑 Default admin user created!
arcane  | Dec 09 23:23:20.528 INF 🔑 Default admin username username=arcane
arcane  | Dec 09 23:23:20.528 INF 🔑 Default admin password was generated and written to a file file=data/initial-admin-password
```

## プロジェクトの置き場所とマウントのパス

`compose.yaml` では `/home/alice/arcane/projects` を、ホストとコンテナの両方で同じパスにマウントした。この置き方が基本になる。

Arcane はプロジェクトの Compose ファイルを自分のコンテナの中から読み、Docker のデーモンに「このコンテナを作れ」と指示する。デーモンはホストで動いているので、Compose ファイルに `./html:/usr/share/nginx/html` と書いたとき、`./html` はホストのパスとして解釈される。マネージャーから見えるパスとホストのパスが同じなら、相対パスのマウントがどちらから見ても同じ場所を指す。

マウント先をホストと変えても動く。たとえば、ホストの `/home/alice/p4` を、コンテナの `/srv/projects` にマウントし、`ARCANE_PROJECTS_DIRECTORY=/srv/projects` と書いたとする。Arcane は自分のコンテナのマウントを調べ、コンテナの `/srv/projects/demo/site` をホストの `/home/alice/p4/demo/site` に読み替えてから、デーモンにマウントを依頼する。この読み替えが自動でできないときは、`ARCANE_PROJECTS_DIRECTORY` に `<コンテナのパス>:<ホストのパス>` の形で、両方を書く（どういうときに自動でできなくなるか、この形が動くかは、動かして確かめていない）。

```yaml
    environment:
      - ARCANE_PROJECTS_DIRECTORY=/srv/projects:/home/alice/p4
    volumes:
      - /home/alice/p4:/srv/projects
```

`ARCANE_PROJECTS_DIRECTORY` を設定しなければ、`/app/data/projects` になる。この場所はデータのボリューム（Compose がプロジェクト名 `arcane` を前に付けた `arcane_arcane-data`）の中なので、`docker volume rm` でボリュームを消すとプロジェクトのファイルも消える。

## `PUID` と `PGID` でファイルの持ち主を決める

マネージャーのコンテナは準備のためにまず root で起動し、そのあと権限の低いユーザーに切り替える。切り替え先のユーザー ID とグループ ID は、環境変数 `PUID` と `PGID` で決める。決めなければ、どちらも `65532` になる。マネージャーが作るファイル（`/app/data` のデータベースと、プロジェクトのファイル）の持ち主は、この ID になる。

プロジェクトを置くディレクトリを、ホストのふつうのユーザーで作ると、持ち主はそのユーザーである。

```console
$ id -u
1000
$ ls -ld ~/arcane/projects
drwxr-xr-x    5 alice    alice         4096 Dec  9 23:21 /home/alice/arcane/projects
```

別のディレクトリ `/home/alice/p5` を同じようにホストのユーザーで作り、`PUID` を決めずに `65532` のままマネージャーを動かすと、そこには書き込めない。プロジェクトを作ろうとすると、次のように断られる。

```text
failed to create project directory: /home/alice/p5/demo5: create directory "/demo5": mkdirat demo5: permission denied (projects directory /home/alice/p5 must be writable by uid 65532)
```

`PUID=1000`、`PGID=1000` を渡すと、同じディレクトリにプロジェクトを作れた。ホストのユーザーとして、プロジェクトのファイルを手で編集したいときも、そのユーザーの ID を指定する。

```yaml
    environment:
      - PUID=1000
      - PGID=1000
```

Docker ソケットのグループは、Arcane が自動で合わせる（ソースで確かめた。動かして確かめていない）。

## 実行ファイルを直接動かす

コンテナを使わずに、リリースページの実行ファイルを動かすこともできる。`arcane_linux_amd64` のような名前のファイルを、`arcane` として置き、実行権限を付ける。画面を含めて、必要なものがすべて 1 つのファイルに入っている。ホストの Docker ソケットにアクセスできるユーザーで動かす。

```console
$ cd ~/bin-test
$ ./arcane version
Arcane version: 3.2.1
Git revision: e48ad82dc0ff0531e909bf86006a251b4112b416
Go version: go1.27.4
OS/Arch: linux/amd64
```

設定は環境変数で渡す。コンテナの場合と同じ変数が使える。ここでは、すでに動いているマネージャーと重ならないよう、ポートを `3560` にする。

```console
$ ARCANE_PORT=3560 ARCANE_ENCRYPTION_KEY=$(cut -d= -f2- ~/arcane/.env) ARCANE_PROJECTS_DIRECTORY=$HOME/bin-test/projects ./arcane > arcane.log 2>&1 & echo $! > arcane.pid
$ sleep 5; curl -s localhost:3560/api/health
{"$schema":"http://localhost:3560/api/api/schemas/HealthResponse.json","status":"UP"}
$ ls data
arcane.db
arcane.db-shm
arcane.db-wal
arcane.francis.db
arcane.francis.db-shm
arcane.francis.db-wal
initial-admin-password
```

データベースとパスワードのファイルは、実行したディレクトリの `data/` に作られる。`arcane.db` が SQLite のデータベースで、`-shm` と `-wal` の付いたファイルは SQLite の補助のファイルである。`arcane.francis.db` は、ソースで Francis と呼ばれている内部の仕組みの名前が付いたデータベースのようだが、役目は確かめていない。止めるには、プロセスを終了する。

```console
$ kill $(cat arcane.pid)
```

## Postgres にデータを保存する

`ARCANE_DATABASE_URL` に Postgres の URL を渡すと、SQLite の代わりに Postgres にデータを保存する。次の Compose ファイルは Postgres のコンテナと、そこにつなぐマネージャーを起動する。マネージャーは `depends_on` と Postgres の `healthcheck` で、データベースが受け付けを始めてから起動する。`.env` は `~/arcane/.env` を `~/arcane-pg` にコピーして使う。

```yaml
services:
  db:
    image: postgres:19-alpine
    environment:
      - POSTGRES_USER=arcane
      - POSTGRES_PASSWORD=arcane-db-pass
      - POSTGRES_DB=arcane
    volumes:
      - db-data:/var/lib/postgresql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U arcane"]
      interval: 3s
      retries: 10

  arcane:
    image: ghcr.io/getarcaneapp/manager:v3.2.1
    ports:
      - "3573:3552"
    environment:
      - ARCANE_ENCRYPTION_KEY=${ARCANE_ENCRYPTION_KEY}
      - ARCANE_DATABASE_URL=postgres://arcane:arcane-db-pass@db:5432/arcane?sslmode=disable
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
    depends_on:
      db:
        condition: service_healthy

volumes:
  db-data:
```

```console
$ cd ~/arcane-pg
$ docker compose up -d
 Network arcane-pg_default Creating
 Volume arcane-pg_db-data Creating
 Volume arcane-pg_db-data Created
 Network arcane-pg_default Created
 Container arcane-pg-db-1 Creating
 Container arcane-pg-db-1 Created
 Container arcane-pg-arcane-1 Creating
 Container arcane-pg-arcane-1 Created
 Container arcane-pg-db-1 Starting
 Container arcane-pg-db-1 Started
 Container arcane-pg-db-1 Waiting
 Container arcane-pg-db-1 Healthy
 Container arcane-pg-arcane-1 Starting
 Container arcane-pg-arcane-1 Started
$ docker compose logs arcane | grep "migration state"
arcane-1  | Dec 09 23:23:35.654 INF Resolved database migration state provider=postgres currentVersion=0 requiredVersion=128
```

ログの `provider=postgres` がデータベースに Postgres を使っていることを示す。

## ヘルスチェック

ヘルスチェックには、イメージに入っている `arcane health` が使える。成功すると何も出力せず、終了コードが 0 になる。

```console
$ docker exec arcane ./arcane health; echo "終了コード: $?"
終了コード: 0
```

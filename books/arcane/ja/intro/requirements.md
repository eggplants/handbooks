# 動作環境

この本はマネージャーとエージェントを Linux の Docker ホストで動かして確かめた。macOS 向けの実行ファイルもあるが、動かして確かめていない。

## OS と CPU

コンテナイメージ（`ghcr.io/getarcaneapp/manager` と `ghcr.io/getarcaneapp/agent`）は、次の四つの CPU 向けに作られている。`docker pull` は動かすホストの CPU に合うものを選ぶ。

- `linux/amd64`
- `linux/arm64`
- `linux/arm/v7`
- `linux/riscv64`

コンテナを使わずに動かすための実行ファイルも、GitHub のリリースページで配られている。

| 実行ファイル | Linux | macOS |
|---|---|---|
| `arcane`（マネージャー）、`arcane-agent` | `amd64`、`arm64`、`armv7`、`386`、`riscv64` | `amd64`、`arm64` |
| `arcane-cli` | `amd64`、`arm64`、`armv7`、`386`、`riscv64` | `arm64` のみ |

Windows 向けの実行ファイルは配られていない。

## Docker

マネージャーは自分のホストの Docker デーモンと、Docker ソケット（Linux では `/var/run/docker.sock`）を通して通信する。ホストに必要なのは Docker Engine である。Compose のプロジェクトは、Arcane が Compose のライブラリ（`docker/compose`）を組み込んで起動するので、ホストに `docker compose` のプラグインは要らない（ソースで確かめた。プラグインのないホストでは、動かして確かめていない）。マネージャーのイメージには `ls` すら入っていない。

```console
$ docker run --rm --entrypoint ls ghcr.io/getarcaneapp/manager:v3.2.1
docker: Error response from daemon: failed to create task for container: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: exec: "ls": executable file not found in $PATH

Run 'docker run --help' for more information
```

デーモンの API のバージョンは、マネージャーが接続するときにデーモンに合わせて折衝し、定期的に確かめ直す。確かめる間隔は設定 `dockerClientRefreshInterval`（既定は 5 分）で決まる。画面での名前は確かめていない。

## ポート

マネージャーが待ち受けるポートは `3552` である。画面、API、エージェントの接続を、このポート 1 つで受ける。`ARCANE_PORT` で変えられる。

## データの置き場所

マネージャーは設定、ユーザー、プロジェクトの情報などをデータベースに保存する。既定はコンテナの `/app/data` に作られる SQLite のファイルである。外部の Postgres に変えることもできる（[「Postgres にデータを保存する」](install.md#postgres-にデータを保存する)）。保存する秘密の値は `ARCANE_ENCRYPTION_KEY` に決めた鍵で暗号化される。この鍵は導入のときに決める。

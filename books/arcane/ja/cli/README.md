# CLI で操作する

夜中に呼ばれて、ブラウザーを開かずに、手元の端末から Arcane に尋ねたい。コンテナの一覧、止まっているプロジェクト、バックアップの状態は、`arcane-cli` で取れる。この本の実行例の多くも、画面を撮る代わりに、`arcane-cli` で動かしている。

`arcane-cli` はサーバーの API を呼ぶクライアントで、Docker には触れない。ただし、`generate` と `completion` はサーバーを呼ばない。サーバーとは別に配布されている。

## 入れてつなぐ

GitHub のリリースに、Linux（`386`、`amd64`、`arm64`、`armv7`、`riscv64`）と macOS（`arm64`）の `tar.gz`、各ディストリビューションのパッケージ（deb、rpm、apk、Arch の `pkg.tar.zst`）がある（3.2.1 のリリースの一覧で確かめた）。ソースからは `go install getarcane.dev/cli/v3@latest` で入る。入れたら、最初にサーバーの URL と認証を設定する。設定は `config` のコマンドで書く。ここでは、手元の設定を壊さないよう、`-c` で別のファイルを指す。

```console
$ rm -f /tmp/demo.yml
$ arcane-cli -c /tmp/demo.yml config init
Created default config at /tmp/demo.yml
Update values with `arcane config set <key> <value>` or run `arcane auth login`.
$ arcane-cli -c /tmp/demo.yml config set server-url http://localhost:3552 api-key arc_exampleexampleexample1234
Set server_url = http://localhost:3552
Set api_key = arc_...1234

Configuration saved to /tmp/demo.yml
$ arcane-cli -c /tmp/demo.yml config show | head -9

  CLI configuration
  Config file        /tmp/demo.yml
  Auth file          /home/alice/.arcanecli/auth.json
  Server URL         http://localhost:3552
  API key            arc_...1234
  Federated audience (not set)
  Log level          info
  Update channel     (auto)
```

`config show` は API キーの先頭と末尾だけを出す。`-c` を付けないときの設定ファイルは、`~/.config/arcanecli.yml` である（ソースで確かめた）。`config path` で、実際に使っているファイルを確かめられる。

認証は次のどれかで通す。

- API キー: `arcane-cli config set api-key <キー>`。キーは[「API キーで自動化する」](../access/api-keys.md)で作る。自動化にはこれを使う
- OIDC のデバイス認可: `arcane-cli auth login`。外部のプロバイダーで認証し、トークンが `~/.arcanecli/auth.json` に入る。動かして確かめていない
- JWT: `arcane-cli config set jwt-token <トークン>`。ログインで得たトークンを、そのまま渡す（動かして確かめていない）

設定がそろっていて、サーバーに届くかは `doctor` で確かめられる。

```console
$ arcane-cli -c /tmp/demo.yml doctor

  Arcane CLI Diagnostics

┌────────────────┬────────┬────────────────────────┐
│ CHECK          │ STATUS │ DETAILS                │
├────────────────┼────────┼────────────────────────┤
│ config_path    │ ok     │ /tmp/demo.yml          │
│ server_url     │ ok     │ http://localhost:3552  │
│ agent          │ ok     │ all                    │
│ auth           │ ok     │ credentials configured │
│ api_connection │ ok     │ connected              │
└────────────────┴────────┴────────────────────────┘

  ✓ Doctor checks passed
$ arcane-cli version

  Arcane CLI
  Version            3.2.1
  Revision           e48ad82dc0ff0531e909bf86006a251b4112b416

  Arcane Server
  Version            v3.2.1
  Revision           e48ad82dc0ff0531e909bf86006a251b4112b416

  Download at: https://github.com/getarcaneapp/arcane/releases/tag/v3.3.0

  Update available! New version: v3.3.0
```

`doctor` は API キーが有効かまでは確かめない。例の `arc_exampleexampleexample1234` は実在しないキーだが、すべての項目が `ok` になった。`version` は CLI とサーバーのバージョンを並べて出す。`-c` を付けていないので、既定の設定を使う。

## エージェントを選ぶ

`arcane-cli` のコマンドは既定ではすべてのエージェントに対して動く。一覧を取るコマンドはエージェントごとの結果をまとめて返す。1 台に絞るには、`--agent <ID>` を付ける。マネージャーのホストは `--agent 0` である。

```console
$ arcane-cli containers list --agent 0 --json | jq -r '(.data // .)[] | .names[0]' | head -3
arcane
gitea
hook
```

変更をするコマンドでは `--agent` を付けて、対象を 1 台に絞る習慣をつけるとよい。`--agent` を付けずに実行した `settings set` が docker01 と docker02 の両方に届いた（実験で見つけた）。

## JSON で取り出す

`--output json`（`--json`）を付けると、機械で読める JSON が返る。ただし、一覧の形はコマンドによってそろっていない。`{"data": [...]}` を返すものと、配列そのものを返すものがある。`jq` では `(.data // .)` で、どちらにも使えるように書く。

```console
$ arcane-cli projects list --agent 0 --json | jq -r '(.data // .)[] | [.name, .status] | @tsv'
shop	running
wiki	running
notes	running
```

CLI の一覧は 1 回に 20 件までを返す。件数は `config set pagination.default.limit 100` で変えられ、`pagination.resources.<名前>.limit` で、リソースごとにも変えられる。

## ほかの操作

| コマンドとオプション | 内容 |
|---|---|
| `completion <シェル>` | bash、zsh、fish、powershell の補完スクリプトを出す |
| `generate secret` / `apikey` / `tls` / `mtls` | 暗号鍵、API キー、HTTPS の証明書、エージェントの mTLS の証明書を作る。サーバーには何も送らない |
| `self-update` | `arcane-cli` 自身を更新する。動かして確かめていない |
| `podman` | Podman の Pod、Quadlet、Kubernetes の YAML、シークレットを扱う。この本は Podman を扱わないので、動かして確かめていない |
| `--yes` | 確認を省く |
| `--request-timeout 2m` | 1 回の呼び出しの待ち時間を変える |
| `--no-color` | 色を付けない |

操作ごとのコマンドが主に出てくる章は、次のとおりである。コンテナの中の `/app/arcane` にも `admin` があり、パスワードの再設定はこちらで行う。`arcane-cli admin` とは別物である（[「管理者のパスワードを忘れたとき」](../access/recovery.md)）。

| 章 | コマンド |
|---|---|
| 第 3 部 | `projects`、`templates`、`variables` |
| 第 4 部 | `agents` |
| 第 5 部 | `containers`、`images`、`volumes`、`networks`、`registries`、`system` |
| 第 6 部 | `updater`、`gitops`、`repos`、`admin backups`、`volumes backups` |
| 第 7 部 | `activities`、`jobs`、`admin notifications`、`webhooks` |
| 第 8 部 | `admin users`、`admin roles`、`admin api-keys`、`admin oidc`、`auth` |
| 第 9 部 | `settings`、`system`、`images vulnerabilities` |

## 3.2.1 で動かなかったコマンド

動かして確かめた範囲で、期待どおりに動かなかったコマンドを挙げる。確かめたのは、`admin users create`、`admin oidc create`、`admin backups delete` を API で呼べば、同じことができる点までである。

| コマンド | 起きたこと |
|---|---|
| `admin users create` | 422 で断られる。空の `timeFormat` を送るため（[「ユーザーと権限」](../access/README.md)） |
| `admin oidc create` | 422 で断られる。空の `source` を送るため（[「OIDC でシングルサインオンにする」](../access/oidc.md)） |
| `admin backups delete` / `restore` | 対象が `--agent 0` に固定されていて、エージェントのバックアップに届かない |
| `admin notifications settings get` | 出力の解析に失敗する |
| `templates get <名前>` | 異常終了した |

API は[「API を直接呼ぶ」](../api/README.md)で扱う。

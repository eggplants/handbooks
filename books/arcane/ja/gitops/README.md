# Git のリポジトリと同期する

`compose.yaml` は Git のリポジトリで管理している。変更はプルリクエストで確かめてからマージする。マージしたら、ホストのプロジェクトにも反映したい。Arcane の Git 同期はリポジトリの `compose.yaml` をプロジェクトに取り込む（Pull）。逆に、Arcane のプロジェクトの `compose.yaml` をリポジトリに書き出す（Push）こともできる。両方を 1 つの同期で行う「Pull and push」もあり、向きは全部で 3 つある。

例では社内の Git サーバーとして Gitea を使い、リポジトリ `alice/stack` の `apps/site/compose.yaml` を同期する。

![Git 同期の 2 つの向き。Pull はリポジトリの compose.yaml をプロジェクトに取り込み、Push はプロジェクトの compose.yaml をリポジトリに書き出す](../images/gitops-direction.svg)

## リポジトリを登録する

最初に、リポジトリの場所と認証の情報を登録する。サイドバーの Git Syncs の下の「Git リポジトリ」で追加するか、CLI で登録する。

```console
$ arcane-cli repos create --name stack --url http://10.89.77.2:3000/alice/stack.git --auth-type http --username alice --token Gitea-pass-2026

  ✓ Repository created successfully
  ID                 0bfc9513-8a4f-4266-acaa-e33fc4215152
  Name               stack
  URL                http://10.89.77.2:3000/alice/stack.git
  Auth Type          http
  Enabled            true
$ arcane-cli repos test $(arcane-cli repos list --json | jq -r '.data[0].id')

  ✓ Repository connection test successful
$ arcane-cli repos branches $(arcane-cli repos list --json | jq -r '.data[0].id')

┌────────┬─────────┐
│ BRANCH │ DEFAULT │
├────────┼─────────┤
│ main   │ *       │
└────────┴─────────┘

Total: 1 branches
```

認証の種類は `none`、`http`（ユーザー名とトークン）、`ssh`（鍵ファイル）から選ぶ。SSH ではサーバーのホストキーの検証を `strict`、`accept_new`、`skip` から選ぶ（SSH は動かして確かめていない）。コマンドラインに書いたトークンは、シェルの履歴に残る。本物のトークンは、画面から入力するほうがよい。`repos create` の `--author-name` と `--author-email` は Arcane が Push するときのコミットの作者になる。

登録のシートの「プロバイダー」欄（GitHub、GitLab、Gitea、Bitbucket）は、ファイルやコミットへのリンクの形に使われる。空にすると、URL から推測する。プロジェクトの一覧の「プロバイダー」とは別のものである。

## Pull: リポジトリからプロジェクトを作る

同期を作る。画面では Git Syncs の「Add 同期」を押す。

![Git 同期を追加するシート。Pull、Push、Pull and push の 3 つの向きから選ぶ](../images/screen-gitops-add.png)

「Pull」を選び、同期の名前、リポジトリ、ブランチ、リポジトリの中の `compose.yaml` のパスを決める。「Project」の欄で「新しいプロジェクトを作成する」を選べば、同期の名前のプロジェクトができる。既存のプロジェクトを選ぶと、そのファイルはリポジトリの内容で上書きされる。ローカルの `.env` の値は残る（動かして確かめていない）。CLI の `--mode` では Pull が `deploy`、Push が `backup` である。

```console
$ arcane-cli gitops create --name site --repo-id $(arcane-cli repos list --json | jq -r '.data[0].id') --branch main --compose-path apps/site/compose.yaml --project-name site --agent 0

  ✓ GitOps sync site created successfully (ID: 948a1d23-5bb9-4e6a-a36f-838193986956)
$ arcane-cli gitops list --agent 0

┌──────────────────────────────────────┬──────┬────────┬────────┬───────────┬─────────────┬─────────────────────┐
│ ID                                   │ NAME │ MODE   │ BRANCH │ AUTO-SYNC │ LAST STATUS │ LAST SYNC           │
├──────────────────────────────────────┼──────┼────────┼────────┼───────────┼─────────────┼─────────────────────┤
│ 948a1d23-5bb9-4e6a-a36f-838193986956 │ site │ deploy │ main   │ false     │ success     │ 2026-12-09 23:51:27 │
└──────────────────────────────────────┴──────┴────────┴────────┴───────────┴─────────────┴─────────────────────┘

  Showing: 1/1 gitops syncs
$ cat ~/arcane/projects/site/compose.yaml
services:
  site:
    image: nginx:alpine
    ports:
      - "8500:80"
```

作った直後に、最初の同期が走った。プロジェクト `site` ができて、`compose.yaml` がリポジトリの内容になっている。このあと `projects up` を実行するまで、コンテナはできていない。

```console
$ arcane-cli projects up site --agent 0
 Network site_default Creating
 Network site_default Created
 Container site-site-1 Creating
 Container site-site-1 Created
 Container site-site-1 Starting
 Container site-site-1 Started
 Container site-site-1 Waiting
 Container site-site-1 Healthy

  ✓ Project site started successfully
$ docker ps --format '{{.Names}} {{.Ports}}' --filter name=site
site-site-1 0.0.0.0:8500->80/tcp, [::]:8500->80/tcp
```

## リポジトリの変更を反映する

リポジトリでポートを `8501` に変えて、コミットして、push する。

```console
$ cd ~/stack-src
$ sed -i 's/8500:80/8501:80/' apps/site/compose.yaml
$ git commit -q -am "move site to 8501"
$ git push -q origin main
$ cd ~
$ arcane-cli gitops sync site --agent 0

  ✓ Sync triggered successfully: Successfully synced compose file from apps/site/compose.yaml to project site
$ grep 850 ~/arcane/projects/site/compose.yaml
      - "8501:80"
$ docker ps --format '{{.Names}} {{.Ports}}' --filter name=site
site-site-1 0.0.0.0:8501->80/tcp, [::]:8501->80/tcp
```

同期で `compose.yaml` が書き換わり、動いていたコンテナも新しいポートで作り直された。`gitops sync` は同期をいますぐ実行する。

先にプロジェクトを `down` で止めておき、ポートを `8503` に変えて同期する。プロジェクトが止まっているときは、同期はファイルだけを書き換える。コンテナは起動も作り直しもされない。

```console
$ cd ~/stack-src
$ sed -i 's/8501:80/8503:80/' apps/site/compose.yaml
$ git commit -q -am "move site to 8503"
$ git push -q origin main
$ cd ~
$ arcane-cli gitops sync site --agent 0

  ✓ Sync triggered successfully: Successfully synced compose file from apps/site/compose.yaml to project site
$ grep 850 ~/arcane/projects/site/compose.yaml
      - "8503:80"
$ docker ps --format '{{.Names}} {{.Ports}}' --filter name=site
```

## 一定の間隔で自動的に同期する

`--auto-sync` と `--interval`（分）で、定期的に Pull する。

```console
$ arcane-cli gitops update site --auto-sync --interval 1 --agent 0

  ✓ GitOps sync site updated successfully
$ grep 850 ~/arcane/projects/site/compose.yaml
      - "8504:80"
$ docker ps --format '{{.Names}} {{.Ports}}' --filter name=site
site-site-1 0.0.0.0:8504->80/tcp, [::]:8504->80/tcp
$ arcane-cli gitops update site --auto-sync=false --agent 0

  ✓ GitOps sync site updated successfully
```

プロジェクトを `up` で起動し直し、自動同期を有効にしてから、リポジトリでポートを `8504` に変えて push した。手で同期していないのに、1 分ほどで、新しいポートのコンテナが動いた。Git Syncs の一覧の「自動同期」が「Enabled」になり、「コミット」の欄に同期したコミットの ID が出る。「同期状態」には成功と失敗のほか、Push の同期では「バックアップ済み」と出る。次のスクリーンショットは `site` の自動同期を有効にしたまま撮ったので、実行例の順とは時点が違う。

![Git Syncs の一覧。Pull の site と Push の shop-backup が並ぶ](../images/screen-gitops-list.png)

## Push: プロジェクトをリポジトリに書き出す

ホストの Arcane で編集している `compose.yaml` を、バックアップとして、リポジトリに残す。向きを「Push」にして、書き出すプロジェクトと、リポジトリの中の書き出し先のディレクトリを決める。

```console
$ arcane-cli repos update $(arcane-cli repos list --json | jq -r '.data[0].id') --author-name "Arcane Bot" --author-email arcane@example.com

  ✓ Repository updated successfully
  ID                 0bfc9513-8a4f-4266-acaa-e33fc4215152
  Name               stack
  URL                http://10.89.77.2:3000/alice/stack.git
  Auth Type          http
  Enabled            true
$ arcane-cli gitops create --name shop-backup --repo-id $(arcane-cli repos list --json | jq -r '.data[0].id') --branch main --mode backup --project shop --backup-directory backups/shop --agent 0

  ✓ GitOps sync shop-backup created successfully (ID: 78c0d784-c3c5-4574-8fac-d95c948719b4)
$ arcane-cli gitops status shop-backup --agent 0

  GitOps Sync Status
  ID                 78c0d784-c3c5-4574-8fac-d95c948719b4
  Auto Sync          false
  Last Sync          2026-12-09 23:53:24
  Last Status        success
  Last Commit        97797cff2eef20d098ca2ecb48abb710e4cc6729
$ curl -s -u alice:Gitea-pass-2026 'localhost:3000/api/v1/repos/alice/stack/git/trees/main?recursive=1' | jq -r '.tree[].path'
apps
apps/site
apps/site/compose.yaml
backups
backups/shop
backups/shop/compose.yaml
$ curl -s -u alice:Gitea-pass-2026 'localhost:3000/api/v1/repos/alice/stack/commits?limit=1' | jq -r '.[0] | [.commit.author.name, .commit.message] | @tsv'
Arcane Bot	Back up shop from Arcane (arcane)\n\nadded compose.yaml
```

`shop` の `compose.yaml` が `backups/shop/` に書き出された。コミットの作者はリポジトリに決めた「Arcane Bot」である。Push の同期では、ファイルを保存するたびに書き出す設定（`--backup-on-save`）が既定で有効である（動かして確かめていない）。`compose.yaml` のほかに書き出すパスは `--backup-path` で足す。書き出す前に、変更の内容は `gitops preview` で見られる。

```console
$ arcane-cli gitops preview shop-backup --agent 0

  GitOps Push Preview
  State              clean
  Remote Commit      97797cff2eef20d098ca2ecb48abb710e4cc6729

┌──────┬────────┬──────────┐
│ PATH │ CHANGE │ CONFLICT │
├──────┼────────┼──────────┤
└──────┴────────┴──────────┘
```

「Pull and push」は、動かして確かめていない。

## 同期を消すとき

同期を消しても、プロジェクトは残る。

```console
$ arcane-cli gitops delete site --agent 0 --yes

  ✓ GitOps sync site deleted successfully
$ arcane-cli projects list --agent 0 | grep -c site
1
```

コンテナが残るか、別の同期につなぎ直せるかは、動かして確かめていない。

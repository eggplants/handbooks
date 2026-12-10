# コンテナを操作する

Arcane を入れるずっと前から、`docker run` で動かしているコンテナがある。名前は `solo` とする。コンテナの扱いは `docker` コマンドで足りているようにも見えるが、ホストが 2 台になると、どのホストの `docker logs` を見ているのかを、そのつど意識しなくてはならない。

## 起動済みのコンテナが一覧に出る

ホストで、ふつうに `docker run` する。Arcane に対しては何も操作しない。

```console
$ docker run -d --name solo -p 8300:80 --restart unless-stopped nginx:alpine
74c68134059dfc888d2ca0c3dd9dea2ec34f0db0c268fb080ac6aed17cefb15b
$ arcane-cli containers list --agent 0 | grep -E "NAME|solo"
│ ID           │ NAME            │ IMAGE                               │ STATE   │ STATUS                    │
│ 74c68134059d │ solo            │ nginx:alpine                        │ running │ Up 8 seconds              │
```

Arcane の Containers の一覧には、数秒でこのコンテナが現れる。Compose のプロジェクトに属するコンテナは、名前の横にプロジェクト名のタグが付く。`solo` には付かない。Arcane が管理しているのは、ホストの Docker が知っているコンテナ全部で、Arcane から起動したコンテナだけではない。ただし、Arcane が自分で作るヘルパーのコンテナは一覧に出ない（[「別のホストへ移す、書き出す」](../projects/transfer.md)）。

## 詳細画面のタブ

一覧のコンテナ名を押すと詳細画面が開く。タブは次の順に並ぶ。

| タブ | 内容 |
|---|---|
| Overview | イメージ、稼働時間、IP アドレス、ID、再起動ポリシー、公開しているポート、コマンド。「自動更新」のスイッチもここにある |
| Metrics | CPU、メモリ、ネットワークの使用量 |
| プロセス | コンテナの中で動いているプロセス。数秒ごとに更新される |
| Logs | ログ |
| Shell | ブラウザーの中のシェル |
| 環境 | 環境変数の一覧 |
| Labels | ラベル |
| Networks | つながっているネットワークと、そこでの IP アドレス |
| 作曲する | Compose のプロジェクトに属するコンテナだけに出る。そのプロジェクトの `compose.yaml` を開く。画面の「作曲する」は、Compose の機械訳である |
| Inspect | `docker inspect` の内容 |

Logs のタブは開いただけではログが出ない。右上の再生のボタンを押すと、ログの取得が始まる。

![Logs のタブ。上に CPU とメモリの使用量があり、下にログが並ぶ](../images/screen-container-logs.png)

ログの右上にあるボタンで、行数の指定、検索、ダウンロードもできる。Shell のタブはブラウザーの中で、コンテナの `sh` につながる。シェルの種類と、実行するユーザーを選べる。ホストに SSH でつながなくても、`docker exec -it` と同じことができる。

## アクションのメニューと止めたときのプロジェクトの状態

詳細画面の右上には「Stop」「Restart」と、「アクション」のメニューがある。

![solo のアクションのメニュー。ライフサイクル、デプロイ、管理、危険地帯の項目が並ぶ](../images/screen-container-menu.png)

- 「一時停止」: コンテナの全プロセスを凍結する（`docker pause`）
- 「Redeploy」: イメージを取得して、コンテナを作り直す
- 「編集」: コンテナの設定を書き換える。Compose のプロジェクトのコンテナには、この項目が出ない
- 「コミット」: 動いているコンテナの状態から、新しいイメージを作る
- 「殺す」: コンテナのメインのプロセスにシグナルを送る（`docker kill`）
- 「Remove」: コンテナを消す

メニューの項目は止める操作のほかは動かして確かめていない。Compose のプロジェクトに属するコンテナを、Arcane から止めると、プロジェクトの状態に反映される。

```console
$ arcane-cli containers stop shop-cache-1 --agent 0

  ✓ Container shop-cache-1 stopped successfully
$ arcane-cli projects list --agent 0 | grep -E "NAME|shop"
│ ID                                   │ NAME  │ STATUS            │ SERVICES │ RUNNING │ CREATED              │
│ 0cd832f3-4076-4150-806e-281654a5a851 │ shop  │ partially running │ 2        │ 1       │ 2026-12-09T23:45:29Z │
$ arcane-cli containers start shop-cache-1 --agent 0

  ✓ Container shop-cache-1 started successfully
```

2 つのサービスのうち 1 つを止めたプロジェクトは、「partially running」になる。

## 設定を書き換える

`solo` の公開ポートを `8300` から `8301` に変え、メモリの上限を付けたい。詳細画面の「アクション」の「編集」で、フォームから変えられる。CLI では `arcane-cli containers edit` が編集できる設定を JSON で出力する。

```console
$ arcane-cli containers edit solo --agent 0 > solo.json
$ jq '.hostConfig | {portBindings, restartPolicy, memory}' solo.json
{
  "portBindings": {
    "80/tcp": [
      {
        "hostPort": "8300"
      }
    ]
  },
  "restartPolicy": {
    "name": "unless-stopped",
    "maximumRetryCount": 0
  },
  "memory": 0
}
```

JSON を書き換えて、`-f` で渡すと、その設定でコンテナが作り直される。

```console
$ jq '.hostConfig.portBindings["80/tcp"][0].hostPort="8301" | .hostConfig.memory=268435456' solo.json > solo-edit.json
$ docker ps --format '{{.ID}} {{.Names}} {{.Ports}}' --filter name=solo
74c68134059d solo 0.0.0.0:8300->80/tcp, [::]:8300->80/tcp
$ arcane-cli containers edit solo --agent 0 -f solo-edit.json --yes

  ✓ Container solo edited successfully
  New ID             7e110c454fb013d6d65281611f2d164363cf5c3d3ef0620093fe8b80b2e8acc2
$ docker ps --format '{{.ID}} {{.Names}} {{.Ports}}' --filter name=solo
7e110c454fb0 solo 0.0.0.0:8301->80/tcp, [::]:8301->80/tcp
$ docker inspect solo --format '{{.HostConfig.Memory}} {{.HostConfig.RestartPolicy.Name}}'
268435456 unless-stopped
```

コンテナの ID が変わり、ポートとメモリの上限が新しくなった。再起動ポリシーはそのまま残っている。コンテナを作り直すので、コンテナの中に書いたファイルは消える。データはボリュームに置いておく。

Compose のプロジェクトのコンテナは、この方法で書き換えない。`compose.yaml` を直して、プロジェクトを再デプロイする（[「ファイルを編集して反映する」](../projects/edit.md)）。

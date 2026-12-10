# プロジェクトの一覧と日々の操作

プロジェクトが増えてくると、どれが動いていて、どれが止まっているのかを、一覧で素早く見分けたくなる。Projects の画面はその確認と、よく使う操作の入口である。

## 一覧の見かた

![Projects の一覧。上に合計、Running、Stopped、アーカイブの数が出て、その下に検索とフィルターがある](../images/screen-projects-list.png)

上段にはすべてのホストのプロジェクトを合わせた、合計、実行中、停止中、アーカイブ済みの数が出る。検索の欄とフィルター（「エージェント」「Tags」「Labels」「Updates」「Status」。「Tags」はタグを付けたあとに出る）で、表を絞り込める。表の列は「エージェント」「Name」「Tags」「Working Directory」「プロバイダー」「Status」「Updates」「Created」である。「プロバイダー」が `Local` のプロジェクトは、ホストのディレクトリに `compose.yaml` を置いたものである。Git のリポジトリから同期するものは、`Local` 以外になる（[「Git のリポジトリと同期する」](../gitops/README.md)）。

右上の「Update Projects」を押すと、確認のダイアログが出る。ダイアログによれば、すべてのイメージの更新を確かめ、更新待ちのプロジェクトを、画面で選んでいるエージェントで再デプロイする。動かして確かめていない（[「イメージの更新を検出して、反映する」](../updates/README.md)）。

## タグを付ける

プロジェクトが多いときは、タグで分けておく。一覧の「Tags」の列の `+` を押すか、CLI の `arcane-cli projects tag` を使う（CLI の用意は[「CLI で操作する」](../cli/README.md)）。

```console
$ arcane-cli projects tag shop --agent 0 --add demo

  ✓ Tags updated for project shop
  Tags               demo
$ arcane-cli projects tags --agent 0

┌──────┬───────┐
│ NAME │ COLOR │
├──────┼───────┤
│ demo │ gray  │
└──────┴───────┘
```

タグはホストごとに管理される。タグを付けたプロジェクトは、一覧の「Tags」の列に出る。

## 止めて一覧から隠す

使わなくなったが、消したくはないプロジェクトは、「アーカイブ」にする。詳細画面の「アクション」のメニューにある「アーカイブ」は、プロジェクトが止まっているときだけ押せる。

```console
$ arcane-cli projects down shop --agent 0

  ✓ Project shop stopped successfully
$ arcane-cli projects archive shop --agent 0

  ✓ Project shop archived successfully
$ arcane-cli projects counts --agent 0

  Project Counts
  runningProjects    1
  stoppedProjects    1
  totalProjects      3
  archivedProjects   1
  updatesAvailable   0
$ ls ~/arcane/projects
notes
shop
wiki
```

アーカイブしたプロジェクトは一覧から消え、上段の「アーカイブ」の数に数えられる。合計にも含まれる。ファイルはディスクに残っている。一覧の「アーカイブを表示」のスイッチを入れると、また見える。

アーカイブしたプロジェクトは、CLI では名前で指定できない。`--archived true` で ID を調べてから、`unarchive` に ID を渡す。

```console
$ arcane-cli projects list --agent 0 --archived true

┌──────────────────────────────────────┬──────┬─────────┬──────────┬─────────┬──────────────────────┐
│ ID                                   │ NAME │ STATUS  │ SERVICES │ RUNNING │ CREATED              │
├──────────────────────────────────────┼──────┼─────────┼──────────┼─────────┼──────────────────────┤
│ ef146f9f-a60d-44cb-b47e-95c9b99b95b2 │ shop │ stopped │ 2        │ 0       │ 2026-12-09T23:23:20Z │
└──────────────────────────────────────┴──────┴─────────┴──────────┴─────────┴──────────────────────┘

  Showing: 1/1 projects
$ arcane-cli projects unarchive "$(arcane-cli projects list --agent 0 --archived true --json | jq -r '.data[0].id')" --agent 0

  ✓ Project shop unarchived successfully
```

## プロジェクトのメニュー

詳細画面の「アクション」のメニューには、次の項目がある。

![プロジェクトの「アクション」のメニュー。Pull、プルして出力を確認する、アーカイブ、Copy or Move、エクスポート、ダッシュボードにピン留めする、Destroy が並ぶ](../images/screen-project-actions.png)

- 「Pull」: プロジェクトのイメージを取得する。コンテナは作り直さない
- 「プルして出力を確認する」: 取得の出力を、画面で見ながら進める
- 「アーカイブ」: 上で説明した
- 「Copy or Move」: 別のホストへ、コピーするか移す（[「別のホストへ移す、書き出す」](transfer.md)）
- 「エクスポート」: プロジェクトを 1 つのファイルに書き出す（[「別のホストへ移す、書き出す」](transfer.md)）
- 「ダッシュボードにピン留めする」: ダッシュボードにこのプロジェクトのカードを置く
- 「Destroy」: コンテナと、プロジェクトのファイルを消す（[「最初のプロジェクトを動かす」](../basics/first-project.md)）

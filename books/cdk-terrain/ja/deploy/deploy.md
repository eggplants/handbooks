# `cdktn deploy`: 反映する

`cdktn deploy` は、`cdktn diff` と同じ計画を出して承認を待ち、承認されると `apply` を実行する。基本の使い方は[「`cdktn diff` / `cdktn deploy`: 変更を確かめて反映する」](../basics/deploy.md)で説明した。ここでは、スタックが複数あるときの動きと、オプションを説明する。

## スタックを指定する

`cdktn deploy` は、反映するスタックを名前で指定する。複数をまとめて渡せる。

```console
$ cd ~/multi
$ cdktn deploy base app --auto-approve
base  local_file.base-conf: Creating...
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
app  local_file.app-conf: Creating...
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

`base` が先に反映され、そのあとに `app` が反映された。名前の順番ではなく、依存の順番で進むので、`cdktn deploy app base` と書いても同じである。すべてのスタックを対象にするには、`*` を渡す。シェルに展開されないよう、引用符で囲む。

```console
$ cdktn deploy "*" --auto-approve
base  No changes. Your infrastructure matches the configuration.
Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
app  No changes. Your infrastructure matches the configuration.
Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
```

## `--ignore-missing-stack-dependencies`: 依存を無視する

`app` だけを反映しようとすると、依存する `base` が対象に含まれていないので、`cdktn` は実行する前に止まる。

```console
$ cdktn deploy app --auto-approve

Usage Error: The following dependencies are not included in the stacks to run: base. Either add them or add the --ignore-missing-stack-dependencies flag.
```

`base` はすでに反映してあって、今回は `app` だけを動かしたいときは、`--ignore-missing-stack-dependencies` を付けると、依存の確認を省ける。

```console
$ cdktn deploy app --auto-approve --ignore-missing-stack-dependencies
app  No changes. Your infrastructure matches the configuration.
Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
```

依存の確認は、指定の漏れに気づくためのもので、`base` が反映済みかどうかは調べない。付けるのは、依存先がすでに最新だと分かっているときだけにする。

## 承認はスタックごとに求められる

`--auto-approve` を付けずに、複数のスタックを反映すると、承認の選択肢（`Approve`、`Dismiss`、`Stop`）はスタックごとに出る。選択肢のメッセージには、対象のスタックの名前が入る。`Dismiss` を選ぶと、そのスタックは反映されず、それに依存するスタックの計画も止まる。

## オプション

| オプション | 内容 |
|---|---|
| `--auto-approve` | 承認を求めずに反映する |
| `--ignore-missing-stack-dependencies` | 指定したスタックの依存先が、指定に含まれているかの確認を省く |
| `--parallelism` | 同時に反映するスタックの数。既定は無制限（`-1`） |
| `--terraform-parallelism` | Terraform の `-parallelism` に渡す値。スタックの中のリソースの並列度 |
| `--refresh-only` | 計画を、Terraform の外で加えられた変更を状態に記録するだけの「refresh-only」にする |
| `--outputs-file`、`--outputs-file-include-sensitive-outputs` | 出力値をファイルに書く（[「`--outputs-file` / `cdktn output`: 出力を取り出す」](output.md)） |
| `--var`、`--var-file` | 変数の値を渡す（[「`--var` / `--var-file`: 変数を渡す」](variables.md)） |
| `--skip-synth` | 合成を省く |
| `--skip-provider-lock` | `providers lock` の実行を止める |
| `--migrate-state` | バックエンドを切り替えたあとで、状態の移行を承認する |
| `--no-color` | 色や装飾を付けない |

`--parallelism` と `--terraform-parallelism` はどちらも並列度だが、対象が違う。前者は `cdktn` が同時に動かすスタックの数で、後者は一つのスタックの中で Terraform が同時に処理するリソースの数である。`cdktn deploy` には `apply` という別名もある。

## `--migrate-state`: バックエンドを切り替えたあと

`main.ts` でバックエンドを変えると、状態の保存先が変わる。バックエンドを切り替えたあとの最初の実行で `--migrate-state` を付けると、`cdktn` は `tofu init` に `-migrate-state` を渡して、状態を新しい保存先へ移すことを承認する。バックエンドの切り替えは[「バックエンドと状態の共有」](../code/backends.md)で説明する。

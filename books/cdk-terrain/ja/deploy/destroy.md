# `cdktn destroy`: 片づける

`cdktn destroy` は、指定したスタックが管理するリソースを削除する。基本の使い方は[「`cdktn destroy`: 作ったものを片づける」](../basics/destroy.md)で説明した。

## 依存される側だけを消さない

`deploy` が依存の確認をするのと同じように、`destroy` も確認をする。`app` が依存している `base` だけを消そうとすると、`cdktn` は、`base` に依存するスタックが対象に入っていないというエラーを出して止まる。

```console
$ cd ~/multi
$ cdktn destroy base --auto-approve

Usage Error: The following dependant stacks are not included in the stacks to run: app. Either add them or add the --ignore-missing-stack-dependencies flag.
```

`app` は、`base` の状態から出力を読んでいる。`base` だけを消すと、その出力がなくなってしまう。すべてのスタックを消すには `*` を渡す。依存する側（`app`）から先に消える。

```console
$ cdktn destroy "*" --auto-approve
app  local_file.app-conf: Destroying... [id=9566be1260703fee723c435da9aca1feac918af0]
Destroy complete! Resources: 1 destroyed.
base  local_file.base-conf: Destroying... [id=5cf2beb112ba035f816c10c29695b2b083601dcc]
Destroy complete! Resources: 1 destroyed.
```

`--ignore-missing-stack-dependencies` を付けると、この確認を省ける。依存する側のスタックがすでに別の手段で消えているときなどに使う。

## オプション

`cdktn destroy` のオプションは `cdktn deploy` から、`--refresh-only`、`--outputs-file`、`--outputs-file-include-sensitive-outputs` を除いたものである。

| オプション | 内容 |
|---|---|
| `--auto-approve` | 承認を求めずに削除する |
| `--ignore-missing-stack-dependencies` | 指定したスタックに依存するスタックが、指定に含まれているかの確認を省く |
| `--parallelism`、`--terraform-parallelism` | 並列度。意味は[「`cdktn deploy`: 反映する」](deploy.md)と同じ |
| `--var`、`--var-file` | 変数の値を渡す |
| `--skip-synth`、`--skip-provider-lock` | 合成と、`providers lock` を省く |
| `--migrate-state` | バックエンドを切り替えたあとで、状態の移行を承認する |
| `--no-color` | 色や装飾を付けない |

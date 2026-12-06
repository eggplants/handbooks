# `--outputs-file` / `cdktn output`: 出力を取り出す

反映したあとで、スタックの出力値を、スクリプトや別のツールから読みたいことがある。`cdktn output` は、状態に保存されている出力値を表示する。

## `cdktn output`: 出力値を表示する

スタックが複数あるときは、名前を渡す。

```console
$ cd ~/multi
$ cdktn output base
base
  config_path = base.conf
  cross-stack-output-local_filebase-conffilename = <sensitive>
  region_value = <sensitive>
```

`sensitive` にした出力と、スタックの間の参照のために `cdktn` が作った出力（`cross-stack-output-` で始まる名前）は、値が `<sensitive>` と表示される。`cdktn output` は、反映済みの状態から値を読むので、先に `cdktn deploy` を実行しておく。

## `--outputs-file`: JSON のファイルに書く

`--outputs-file` にファイル名を渡すと、出力値を JSON で書き出す。`cdktn output` のほか、`cdktn deploy` でも使える。

```console
$ cdktn output base --outputs-file outputs.json
The outputs have been written to /home/alice/multi/outputs.json
$ cat outputs.json
{
  "base": {
    "config_path": "base.conf"
  }
}
```

JSON はスタックの名前をキーにして、その下に出力の名前と値が並ぶ。`sensitive` の出力はファイルに書かれない。値を書くには、`--outputs-file-include-sensitive-outputs` を付ける。

```console
$ cdktn output base --outputs-file outputs-all.json --outputs-file-include-sensitive-outputs
The outputs have been written to /home/alice/multi/outputs-all.json
$ cat outputs-all.json
{
  "base": {
    "config_path": "base.conf",
    "cross-stack-output-local_filebase-conffilename": "base.conf",
    "region_value": "us-east-1"
  }
}
```

秘匿が必要な値を含むファイルを作ることになるので、このファイルの置き場所と、リポジトリにコミットしないことには気をつける。

環境変数でも指定できる。

```console
$ CDKTF_OUTPUTS_FILE=outputs-env.json cdktn output base
The outputs have been written to /home/alice/multi/outputs-env.json
```

## オプション

| オプション | 内容 |
|---|---|
| `--outputs-file` | 出力値を書く JSON のファイル。`cdktn output` と `cdktn deploy` で使える |
| `--outputs-file-include-sensitive-outputs` | `sensitive` の出力も、ファイルに含める |
| `--skip-synth` | `cdktn output` が、合成を省く |
| `--skip-provider-lock` | `cdktn output` が、`providers lock` を実行しない |
| `-a`、`--app`、`-o`、`--output` | `cdktn synth` と同じ |

`cdktn output` には `outputs` という別名もある。

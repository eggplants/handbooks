# `cdktf.json`: プロジェクトの設定ファイル

`cdktn` のコマンドは `cdktf.json` に書かれた設定にもとづいて動く。ファイル名は CDKTF のままである。`cdktn init` が書いた設定を、あとから手で直して使う。

## 置き場所

`cdktn` は、カレントディレクトリの `cdktf.json` を読む。プロジェクトのルート以外で `cdktn synth` を実行すると、ファイルが見つからないというエラーで止まる。

```console
$ cd ~
$ cdktn synth
Usage Error: /home/alice is not a cdktf/cdktn project directory, no cdktf.json found or cdktf.json is missing language / app keys
```

`language` と `app` の二つは必須のキーで、どちらかが欠けていても同じエラーになる。

## キーの一覧

`cdktf.json` に書けるキーは次のとおりである。`cdktn init` は、このうち `language`、`app`、`projectId`、`targetVersions`、`terraformProviders`、`terraformModules`、`context`、`sendCrashReports`、`sendUsageTelemetry`、`$schema` を書く。

| キー | 内容 |
|---|---|
| `language` | アプリケーションの言語。`typescript`、`python`、`java`、`csharp`、`go` のどれか |
| `app` | アプリケーションを実行するコマンド。`cdktn synth` が実行する |
| `output` | 合成した設定の出力先。省くと `cdktf.out` |
| `codeMakerOutput` | `cdktn get` が生成したバインディングの出力先。省くと `.gen`。Java では、パッケージ名の接頭辞になる |
| `terraformProviders` | `cdktn get` でバインディングを生成するプロバイダー |
| `terraformModules` | `cdktn get` でバインディングを生成するモジュール |
| `targetVersions` | プロジェクトが対象にする Terraform と OpenTofu のバージョンの範囲 |
| `validateInstalledBinary` | `true` にすると、`diff`、`deploy`、`destroy` が、インストールされているバイナリが `targetVersions` を満たすかを実行前に確かめる |
| `context` | アプリケーションに渡す値。機能のフラグも、ここに書く |
| `watchPattern` | `cdktn watch` が監視するファイルの glob |
| `languageOptions` | 言語ごとの生成オプション。TypeScript の `importExtension` だけがある |
| `projectId` | `cdktn init` が作った、プロジェクトの匿名の識別子 |
| `sendCrashReports`、`sendUsageTelemetry` | クラッシュ報告と使用状況のテレメトリを送るか |
| `$schema` | このファイルの JSON スキーマの URL。エディターの補完に使える |

`terraformProviders` と `terraformModules` の書き方は[「`cdktn get`: バインディングを生成する」](../providers/get.md)で、`targetVersions` の使い方は[「OpenTofu と Terraform を切り替える」](../recipes/engines.md)で説明する。

## オプションと環境変数で上書きする

`output` のように、コマンドのオプションと同じ名前のキーは、オプションで上書きできる。

```console
$ cd ~/config-demo
$ cdktn synth --output out-option

Generated Terraform code for the stacks: hello
$ ls -d out-option
out-option
```

すべてのオプションは `CDKTF_` の接頭辞を付けた環境変数でも渡せる。オプション名の `-` は `_` になり、大文字で書く。

```console
$ CDKTF_OUTPUT=out-env cdktn synth

Generated Terraform code for the stacks: hello
$ ls -d out-env
out-env
```

## `validateInstalledBinary`: インストールされたバイナリを確かめる

`targetVersions` を満たさないバイナリで実行して、あとで気づくことは起こりうる。`validateInstalledBinary` を `true` にすると、`cdktn diff`、`cdktn deploy`、`cdktn destroy` は、実行の前にバイナリのバージョンを確かめる。次の例は OpenTofu 99.0.0 以降を要求して、わざと失敗させている。

```console
$ jq '.targetVersions = {"opentofu": ">=99.0.0"} | .validateInstalledBinary = true' cdktf.json > cdktf.json.new && mv cdktf.json.new cdktf.json
$ cdktn diff

Usage Error: The installed binary "tofu" is opentofu 1.13.10, which is outside the project's declared targetVersions.opentofu range ">=99.0.0"
```

## `context`: アプリケーションに値を渡す

`context` に書いた値はアプリケーションから `node.tryGetContext` で読める。`cdktn init` は、新しい機能を有効にする二つのフラグを、ここに書く。

| フラグ | `true` のときの働き |
|---|---|
| `failOnConstructsOutsideOfStacks` | `TerraformStack` ではなく `App` の直下にコンストラクトを置くと、合成でエラーにする |
| `canonicalAssetHashes` | `TerraformAsset` のハッシュを、ファイルの種類、権限、アセットのルートからの相対パスも含めて計算する方式にする |

どちらも既存のプロジェクトの挙動を変えないよう、フラグがないときは無効になっている。`cdktn` のソースのコメントは、次のメジャーリリースでフラグをなくし、既定の動作にすると書いている。

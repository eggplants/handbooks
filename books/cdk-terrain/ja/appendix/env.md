# 環境変数

`cdktn` が読む環境変数と、`cdktn` がアプリケーションや Terraform に渡す環境変数の一覧である。

## `cdktn` に指定する

| 変数 | 内容 |
|---|---|
| `CDKTF_<オプション名>` | コマンドのオプションの値。オプション名は大文字にして、`-` を `_` にする（`--output` は `CDKTF_OUTPUT`、`--outputs-file` は `CDKTF_OUTPUTS_FILE`） |
| `TERRAFORM_BINARY_NAME` | 呼び出す Terraform か OpenTofu のコマンド。`--binary` の次に優先される（[「OpenTofu と Terraform を切り替える」](../recipes/engines.md)） |
| `TF_VAR_<名前>` | Terraform の変数の値。Terraform が直接読む（[「`--var` / `--var-file`: 変数を渡す」](../deploy/variables.md)） |
| `SYNTH_HCL_OUTPUT` | `true` か `1` で、合成を HCL で出力する（[「`--hcl`: HCL で出力する」](../synth/hcl.md)） |
| `TF_PLUGIN_CACHE_DIR` | プロバイダーのキャッシュの置き場所。未設定なら、`cdktn` が `~/.terraform.d/plugin-cache` を作って設定する |
| `CDKTF_DISABLE_PLUGIN_CACHE_ENV` | 設定すると、`cdktn` が `TF_PLUGIN_CACHE_DIR` を設定しない |
| `CDKTF_LOG_LEVEL` | ログのレベル。既定は `INFO` |
| `CDKTF_LOG_FILE_DIRECTORY` | 存在するディレクトリを指定すると、そこの `cdktf.log` に、`debug` レベルで書く |
| `CDKTF_HOME` | `cdktn` が、ユーザーの識別子を保存する `config.json` を置くディレクトリ。既定は `~/.cdktf` |
| `CHECKPOINT_DISABLE` | 設定すると、使用状況のテレメトリを送らない |
| `DISABLE_VERSION_CHECK` | 設定すると、新しいバージョンの確認をしない |
| `CI` | 設定されていると、`cdktn init` は、対象の CLI、既存の Terraform プロジェクト、クラッシュ報告、使用状況のテレメトリ、プロバイダーの質問をしない |
| `CDKTF_CONTINUE_SYNTH_ON_ERROR_ANNOTATIONS` | 設定すると、エラーの注釈があっても合成を続ける |

新しいバージョンの確認は 1 日に 1 回行われる。新しいバージョンがあると、`cdktn` のコマンドの出力の先頭に、次のような行が出る。

```text
Newer version of CDK Terrain is available [0.25.2] - Upgrade recommended
```

## `cdktn` が渡す

| 変数 | 渡す相手 | 内容 |
|---|---|---|
| `CDKTF_OUTDIR` | アプリケーション | 合成の出力先（`output` の値） |
| `CDKTF_CONTEXT_JSON` | アプリケーション | `cdktf.json` の `context` を、JSON にした文字列 |
| `CDKTF_TARGET_STACK_ID` | アプリケーション | 合成する対象のスタック。アプリケーションの `App` が読む |
| `SYNTH_HCL_OUTPUT` | アプリケーション | `--hcl` を付けたかどうか（`true` か `false`） |
| `NODE_ENV` | 子プロセス | 未設定なら `production`。`cdktn provider add` が呼ぶ `npm install` も引き継ぐ |
| `TF_APPEND_USER_AGENT` | Terraform、OpenTofu | `cdktn/<バージョン> (+https://github.com/open-constructs/cdk-terrain)` |

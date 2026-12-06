# `cdktf.json` のキー

`cdktf.json` に書けるキーの一覧である。キーごとの説明はリンク先のページにある。

| キー | 設定しないとき | 内容 |
|---|---|---|
| `language` | 必須 | アプリケーションの言語。`typescript`、`python`、`java`、`csharp`、`go` |
| `app` | 必須 | アプリケーションを実行するコマンド（[「`cdktn synth`」](../synth/synth.md)） |
| `output` | `cdktf.out` | 合成した設定の出力先 |
| `codeMakerOutput` | `.gen`（Python のテンプレートは `imports`） | `cdktn get` が生成するバインディングの出力先（[「`cdktn get`」](../providers/get.md)） |
| `terraformProviders` | なし | バインディングを生成するプロバイダー。`"hashicorp/null@~> 3.3"` の形 |
| `terraformModules` | なし | バインディングを生成するモジュール。ローカルのパスか、`"名前空間/名前/プロバイダー@制約"` |
| `targetVersions` | 検査には Terraform 1.5.7 以降と OpenTofu 1.6.0 以降が使われ、`required_version` は書き出されない | 対象にする Terraform と OpenTofu のバージョンの範囲（[「OpenTofu と Terraform を切り替える」](../recipes/engines.md)） |
| `validateInstalledBinary` | `false` | `true` で、実行前にバイナリのバージョンを検査する |
| `context` | なし | アプリケーションに渡す値と、機能のフラグ |
| `watchPattern` | 言語の既定の glob（最初の `cdktn watch` で書き足される） | `cdktn watch` が監視するファイル（[「`cdktn watch`」](../misc/watch.md)） |
| `languageOptions` | なし | 言語ごとの生成オプション。TypeScript の `importExtension`（ESM 向けの `.js` か `.ts`） |
| `projectId` | `cdktn init` が書く UUID | プロジェクトの匿名の識別子 |
| `sendCrashReports` | 送らない | `"true"` でクラッシュ報告を送る |
| `sendUsageTelemetry` | 送る | `"false"` で使用状況のテレメトリを止める。環境変数 `CHECKPOINT_DISABLE` でも止まる |
| `$schema` | なし | JSON スキーマの URL。エディターの補完に使う |

`sendCrashReports` と `sendUsageTelemetry` は、`cdktn init` が書くとき、値を文字列（`"true"`、`"false"`）で書く。

# CDKTF との名前の対応

CDKTF から `cdktn` に移ると、変わる名前と、変わらない名前がある。変わるのはパッケージとコマンドで、変わらないのは設定ファイルと環境変数、リソースの論理 ID である（[「CDKTF から移行する」](../recipes/migrate-from-cdktf.md)）。

## 変わるもの

| 対象 | CDKTF | CDKTN |
|---|---|---|
| コマンド | `cdktf` | `cdktn` |
| CLI の npm パッケージ | `cdktf-cli` | `cdktn-cli` |
| ライブラリの npm パッケージ | `cdktf` | `cdktn` |
| ビルド済みのプロバイダー | `@cdktf/provider-*` | `@cdktn/provider-*` |
| TypeScript の `import` | `from "cdktf"` | `from "cdktn"` |
| `cdktn init` のバージョンのオプション | `--cdktf-version` | `--cdktn-version`（`--cdktf-version` も、廃止予定の別名として使える） |

## 変わらないもの

| 対象 | 名前 |
|---|---|
| 設定ファイル | `cdktf.json` |
| 合成の出力先 | `cdktf.out/` |
| ログのファイル | `cdktf.log` |
| 環境変数の接頭辞 | `CDKTF_` |
| ユーザーの識別子を置くディレクトリ | `~/.cdktf` |
| リソースの論理 ID | 変わらない。状態はそのまま使える |

プロジェクトのコードの中のクラスの名前（`App`、`TerraformStack`、`TerraformVariable` など）も、CDKTF と同じである。

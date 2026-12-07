# Summary

- [はじめに](README.md)

## 第 1 部 イントロダクション

- [イントロダクション](intro/README.md)
  - [`cdktn` とはなにか](intro/what-is-cdktn.md)
  - [動作環境](intro/requirements.md)
  - [`cdktn` の導入](intro/install.md)
- [基本的な使い方](basics/README.md)
  - [`cdktn init`: プロジェクトを作る](basics/init.md)
  - [リソースを書いて `cdktn synth` する](basics/synth.md)
  - [`cdktn diff` / `cdktn deploy`: 変更を確かめて反映する](basics/deploy.md)
  - [`cdktn destroy`: 作ったものを片づける](basics/destroy.md)

## 第 2 部 コマンド

- [プロジェクトの作成](project/README.md)
  - [`--template`: テンプレートを選ぶ](project/template.md)
  - [`--local` / `--target`: 状態の置き場所と実行エンジンを決める](project/local-target.md)
  - [`--from-terraform-project`: 既存の Terraform プロジェクトから始める](project/from-terraform-project.md)
  - [`cdktf.json`: プロジェクトの設定ファイル](project/config.md)
- [プロバイダーとモジュール](providers/README.md)
  - [`cdktn provider add`: プロバイダーを足す](providers/add.md)
  - [`cdktn provider list` / `cdktn provider upgrade`](providers/list-upgrade.md)
  - [`cdktn get`: バインディングを生成する](providers/get.md)
- [合成](synth/README.md)
  - [`cdktn synth`: Terraform の設定を出力する](synth/synth.md)
  - [`--hcl`: HCL で出力する](synth/hcl.md)
  - [`cdktn list`: スタックを一覧する](synth/list.md)
- [反映](deploy/README.md)
  - [`cdktn diff`: 変更を確かめる](deploy/diff.md)
  - [`cdktn deploy`: 反映する](deploy/deploy.md)
  - [`--var` / `--var-file`: 変数を渡す](deploy/variables.md)
  - [`--outputs-file` / `cdktn output`: 出力を取り出す](deploy/output.md)
  - [`cdktn destroy`: 片づける](deploy/destroy.md)
- [そのほかのコマンド](misc/README.md)
  - [`cdktn convert`: HCL をコードに変換する](misc/convert.md)
  - [`cdktn watch`: 変更のたびに反映する](misc/watch.md)
  - [`cdktn debug`: 環境の情報を出す](misc/debug.md)
  - [`cdktn login`: HCP Terraform にログインする](misc/login.md)

## 第 3 部 コードの書き方

- [スタックとコンストラクト](code/constructs.md)
- [リソースとデータソース](code/resources.md)
- [変数、出力、ローカル値](code/variables.md)
- [関数と演算子](code/functions.md)
- [繰り返しと条件](code/iterators.md)
- [モジュール](code/modules.md)
- [バックエンドと状態の共有](code/backends.md)
- [Aspect、アセット、エスケープハッチ](code/aspects.md)

## 第 4 部 テストとレシピ

- [テスト](test/README.md)
- [レシピ](recipes/README.md)
  - [CDKTF から移行する](recipes/migrate-from-cdktf.md)
  - [OpenTofu と Terraform を切り替える](recipes/engines.md)
  - [TypeScript 以外の言語で書く](recipes/python.md)

## 付録

- [`cdktf.json` のキー](appendix/config.md)
- [環境変数](appendix/env.md)
- [CDKTF との名前の対応](appendix/cdktf-names.md)

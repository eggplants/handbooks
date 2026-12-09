# Summary

- [はじめに](README.md)

## 第 1 部 イントロダクション

- [イントロダクション](intro/README.md)
  - [`terraform` とはなにか](intro/what-is-terraform.md)
  - [動作環境](intro/requirements.md)
  - [`terraform` の導入](intro/install.md)
- [基本的な使い方](basics/README.md)
  - [`terraform init`: 作業ディレクトリを初期化する](basics/init.md)
  - [`terraform fmt` / `terraform validate`: 書いた設定を整えて確かめる](basics/fmt-validate.md)
  - [`terraform plan`: 変更の計画を見る](basics/plan.md)
  - [`terraform apply`: 計画を反映する](basics/apply.md)
  - [`terraform destroy`: 作ったものを片づける](basics/destroy.md)

## 第 2 部 設定の書き方

- [設定ファイルの構造](config/README.md)
  - [ブロックと引数の書き方](config/syntax.md)
- [リソースとデータソース](resources/README.md)
  - [`resource`: 管理するものを宣言する](resources/resource.md)
  - [参照と依存関係](resources/dependencies.md)
  - [`count` / `for_each`: 同じものを複数作る](resources/count-for-each.md)
  - [`lifecycle`: 作り直しと削除の振る舞いを変える](resources/lifecycle.md)
  - [`precondition` / `postcondition` / `check`: 前提と結果を確かめる](resources/conditions.md)
  - [`data`: 既存の情報を読む](resources/data.md)
- [変数と出力](values/README.md)
  - [`variable`: 入力を受け取る](values/variable.md)
  - [変数の値の渡し方と優先順位](values/passing.md)
  - [`validation` / `sensitive` / `nullable`: 入力の条件を決める](values/validation.md)
  - [`locals` / `output`: 式に名前を付ける、結果を返す](values/locals-output.md)
- [式と関数](expr/README.md)
  - [文字列とテンプレート](expr/strings.md)
  - [条件式、`for` 式、スプラット式、`dynamic` ブロック](expr/loops.md)
  - [関数](expr/functions.md)
  - [型制約とバージョン制約](expr/constraints.md)
- [機密情報の扱い](secrets/README.md)

## 第 3 部 プロバイダーとモジュール

- [プロバイダー](providers/README.md)
  - [`required_providers`: プロバイダーの要件を書く](providers/requirements.md)
  - [ロックファイルとアップグレード](providers/lock.md)
- [モジュール](modules/README.md)
  - [`module`: 設定を部品にまとめる](modules/module.md)
  - [`source`: モジュールの取得元](modules/source.md)

## 第 4 部 状態

- [状態](state/README.md)
  - [状態ファイルの中身と `terraform state`](state/file.md)
  - [`backend`: 状態の置き場所を変える](state/backend.md)
  - [ロックと `terraform force-unlock`](state/locking.md)
  - [`workspace`: 同じ設定で状態を分ける](state/workspace.md)
- [状態の組み替え](refactor/README.md)
  - [`moved`: 名前を変える](refactor/moved.md)
  - [`import`: 既存のものを取り込む](refactor/import.md)
  - [`removed`: 管理をやめる](refactor/removed.md)
  - [`-replace`: 作り直す](refactor/replace.md)

## 第 5 部 運用

- [計画と反映の指定](run/README.md)
  - [`-out`: 計画を保存して反映する](run/plan-file.md)
  - [`-json`: 機械が読む形で出す](run/json.md)
- [`terraform test`: 設定をテストする](test/README.md)
- [`action`: アクションとプロビジョナー](actions/README.md)

## 第 6 部 レシピ

- [`jq` で計画を検査して CI で止める](recipes/plan-guard.md)
- [環境ごとに値を切り替える](recipes/environments.md)
- [プラグインキャッシュで `terraform init` を速くする](recipes/plugin-cache.md)

## 付録

- [環境変数](appendix/env.md)
- [CLI 設定ファイル](appendix/cli-config.md)
- [作業ディレクトリのファイル](appendix/files.md)

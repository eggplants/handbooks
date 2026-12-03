# Summary

- [はじめに](README.md)

## 第 1 部 イントロダクション

- [イントロダクション](intro/README.md)
  - [`pnpm` とはなにか](intro/what.md)
  - [動作環境](intro/requirements.md)
  - [`pnpm` の導入](intro/install.md)
- [基本的な使い方](basics/README.md)
  - [`pnpm add`: 依存を足す](basics/add.md)
  - [`pnpm install`: ロックファイルどおりに入れる](basics/install.md)
  - [`pnpm run`: スクリプトを実行する](basics/run.md)

## 第 2 部 使い方

- [`node_modules` の形](node-modules/README.md)
  - [ストアとハードリンク](node-modules/store.md)
  - [宣言していない依存は読めない](node-modules/strict.md)
  - [`nodeLinker`: `npm` と同じ平らな形にする](node-modules/hoisted.md)
- [依存を足す・更新する・外す](deps/README.md)
  - [バージョンの指定と取得元](deps/specs.md)
  - [`pnpm update`: 依存を新しくする](deps/update.md)
  - [`pnpm remove`: 依存を外す](deps/remove.md)
  - [`pnpm-lock.yaml` を読む](deps/lockfile.md)
- [依存を調べる](inspect/README.md)
  - [`pnpm list` / `pnpm why`: 入っている依存とその理由](inspect/list.md)
  - [`pnpm outdated`: 新しいバージョンが出た依存を探す](inspect/outdated.md)
  - [`pnpm audit`: 脆弱性のある依存を探す](inspect/audit.md)
- [スクリプトとコマンドを実行する](run/README.md)
  - [`pnpm exec`: 依存のコマンドを実行する](run/exec.md)
  - [`pnx`: 入れずに一度だけ実行する](run/pnx.md)
  - [ライフサイクルスクリプト](run/lifecycle.md)
- [依存から身を守る](security/README.md)
  - [`allowBuilds`: 依存のビルドスクリプトを許可する](security/builds.md)
  - [`minimumReleaseAge`: 公開直後のバージョンを避ける](security/release-age.md)
  - [`trustPolicy`: 信頼の下がったバージョンを断る](security/trust.md)
- [`pnpm` と Node.js のバージョンを固定する](versions/README.md)
  - [`devEngines.packageManager`: `pnpm` のバージョンを固定する](versions/package-manager.md)
  - [`devEngines.runtime`: Node.js のバージョンを固定する](versions/runtime.md)
- [ワークスペース](workspace/README.md)
  - [`workspace:`: ワークスペースのパッケージに依存する](workspace/protocol.md)
  - [`--filter` / `-r`: 対象のプロジェクトを選ぶ](workspace/filter.md)
  - [`catalog:`: バージョンを一か所で決める](workspace/catalogs.md)
  - [`pnpm deploy`: 一つのプロジェクトを取り出す](workspace/deploy.md)
- [設定の置き場所](config/README.md)
  - [`pnpm config`: 設定を読み書きする](config/command.md)
  - [`.npmrc`: レジストリと認証](config/npmrc.md)
- [依存を直す](fix/README.md)
  - [`overrides`: 依存のバージョンを差し替える](fix/overrides.md)
  - [`pnpm patch`: 依存にパッチを当てる](fix/patch.md)
  - [`packageExtensions`: 依存の `package.json` を補う](fix/package-extensions.md)
- [グローバルパッケージ](global.md)

## 第 3 部 レシピ

- [`npm` から移る](recipes/from-npm.md)
- [GitHub Actions で使う](recipes/github-actions.md)
- [Docker イメージを作る](recipes/docker.md)

## 付録

- [設定の一覧](appendix/settings.md)
- [環境変数の一覧](appendix/env.md)

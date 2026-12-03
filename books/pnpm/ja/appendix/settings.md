# 設定の一覧

本書で扱った設定をまとめる。どれもプロジェクトの `pnpm-workspace.yaml` に書ける。「グローバル」の列が「可」のものは、グローバルの `config.yaml`（Linux では `~/.config/pnpm/config.yaml`）にも書ける。置き場所と優先順位は[「設定の置き場所」](../config/README.md)で説明した。

## 依存の安全

| キー | 設定しないとき | グローバル | 内容 |
|---|---|---|---|
| `minimumReleaseAge` | `1440` | 可 | 公開からこの分数がたったバージョンだけを候補にする（[「`minimumReleaseAge`: 公開直後のバージョンを避ける」](../security/release-age.md)） |
| `minimumReleaseAgeExclude` | なし | 可 | `minimumReleaseAge` を当てないパッケージやバージョン |
| `trustPolicy` | `off` | 可 | `no-downgrade` で、信頼の証拠が弱くなったバージョンを断る（[「`trustPolicy`: 信頼の下がったバージョンを断る」](../security/trust.md)） |
| `trustPolicyExclude` | なし | 可 | `trustPolicy` を当てないパッケージやバージョン |
| `trustPolicyIgnoreAfter` | なし | 可 | 公開からこの分数より古いバージョンは信頼を確かめない |
| `blockExoticSubdeps` | `true` | 可 | 依存の依存が Git や URL を使うことを禁じる（[「バージョンの指定と取得元」](../deps/specs.md)） |
| `allowBuilds` | なし | 不可 | 依存ごとにビルドスクリプトを許可（`true`）するか断る（`false`）か（[「`allowBuilds`: 依存のビルドスクリプトを許可する」](../security/builds.md)） |
| `strictDepBuilds` | `true` | 可 | 許可も拒否もしていないビルドスクリプトがあればインストールを失敗させる |
| `dangerouslyAllowAllBuilds` | `false` | 可 | 拒否したもの以外のすべての依存のビルドスクリプトを実行する |
| `ignoreScripts` | `false` | 可 | プロジェクトのものも含め、スクリプトを実行しない |
| `audit.level` | `low` | 不可 | `pnpm audit` が報告する重大度の下限（[「`pnpm audit`: 脆弱性のある依存を探す」](../inspect/audit.md)） |
| `audit.ignore` | なし | 不可 | `pnpm audit` で無視する勧告の ID |

## 依存の解決と書き方

| キー | 設定しないとき | グローバル | 内容 |
|---|---|---|---|
| `saveExact` | `false` | 可 | `pnpm add` で `^` を付けずにバージョンを書く |
| `savePrefix` | `^` | 可 | `pnpm add` でバージョンの前に付ける記号（`^`、`~`、空） |
| `overrides` | なし | 不可 | 依存のバージョンを差し替える（[「`overrides`: 依存のバージョンを差し替える」](../fix/overrides.md)） |
| `packageExtensions` | なし | 不可 | 依存の `package.json` に依存の宣言を足す（[「`packageExtensions`: 依存の `package.json` を補う」](../fix/package-extensions.md)） |
| `patchedDependencies` | なし | 不可 | 依存に当てるパッチ。`pnpm patch-commit` が書く（[「`pnpm patch`: 依存にパッチを当てる」](../fix/patch.md)） |
| `catalog`、`catalogs` | なし | 不可 | `catalog:` で参照するバージョンの範囲（[「`catalog:`: バージョンを一か所で決める」](../workspace/catalogs.md)） |
| `registries` | なし | 一部 | レジストリごとの振り分け（[「`.npmrc`: レジストリと認証」](../config/npmrc.md)） |

## `node_modules` とストア

| キー | 設定しないとき | グローバル | 内容 |
|---|---|---|---|
| `nodeLinker` | `isolated` | 不可 | `node_modules` の形。`hoisted` で npm と同じ平らな形になる（[「`nodeLinker`: `npm` と同じ平らな形にする」](../node-modules/hoisted.md)） |
| `hoistPattern` | `["*"]` | 不可 | `node_modules/.pnpm/node_modules` に並べるパッケージ（[「宣言していない依存は読めない」](../node-modules/strict.md)） |
| `publicHoistPattern` | `[]` | 不可 | `node_modules` の直下に出すパッケージ |
| `shamefullyHoist` | `false` | 不可 | `true` なら、すべてのパッケージを `node_modules` の直下に出す |
| `packageImportMethod` | `auto` | 可 | ストアからの取り込み方（[「ストアとハードリンク」](../node-modules/store.md)） |
| `storeDir` | OS ごとの場所 | 可 | ストアの場所 |

## ワークスペース

| キー | 設定しないとき | グローバル | 内容 |
|---|---|---|---|
| `packages` | なし | 不可 | ワークスペースのプロジェクトのディレクトリのパターン（[「ワークスペース」](../workspace/README.md)） |
| `linkWorkspacePackages` | `false` | 不可 | `workspace:` のない依存も、範囲を満たせばワークスペースのパッケージにリンクする |
| `saveWorkspaceProtocol` | `rolling` | 不可 | ワークスペースのパッケージを足すときの書き方 |

## 実行とバージョンの管理

| キー | 設定しないとき | グローバル | 内容 |
|---|---|---|---|
| `enablePrePostScripts` | `true` | 不可 | `pre` と `post` の付いたスクリプトを前後に実行する（[「ライフサイクルスクリプト」](../run/lifecycle.md)） |
| `verifyDepsBeforeRun` | `install` | 可 | `pnpm run` の前に `node_modules` が古ければどうするか（[「`pnpm run`: スクリプトを実行する」](../basics/run.md)） |
| `dlxCacheMaxAge` | `1440` | 可 | `pnx` が入れたものを使い回す分数（[「`pnx`: 入れずに一度だけ実行する」](../run/pnx.md)） |
| `pmOnFail` | `download` | 可 | 固定した pnpm のバージョンと合わないときの扱い（[「`devEngines.packageManager`: `pnpm` のバージョンを固定する」](../versions/package-manager.md)） |
| `globalShims` | `node`、`deno`、`bun` で有効 | 可 | グローバルの `node` などをプロジェクトの固定に合わせるか（[「`devEngines.runtime`: Node.js のバージョンを固定する」](../versions/runtime.md)） |
| `updateNotifier` | `true` | 可 | 新しい pnpm が出ていると知らせる |

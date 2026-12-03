# GitHub Actions で使う

GitHub Actions のジョブで pnpm を使うには、pnpm と Node.js を入れ、ロックファイルどおりに依存を入れ、テストを走らせる。pnpm のチームが作っている `pnpm/setup` は、この三つを一つのステップで済ませる。

```yaml
# .github/workflows/test.yml
name: test
on:
  push:
  pull_request:
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: pnpm/setup@v3
        with:
          cache: true
      - run: pnpm test
```

`pnpm/setup` は次のことをする。

- pnpm を入れる。バージョンは `package.json` の `devEngines.packageManager` か `packageManager` から読むので、ワークフローにバージョンを書かなくてよい。
- Node.js を入れる。バージョンは `devEngines.runtime`、`.node-version`、`.nvmrc` から読む。どれもなければ、`runtime: node@24` のように入力で渡す。`actions/setup-node` は要らない。
- `pnpm install` を実行する。GitHub Actions は環境変数 `CI` を設定するので、ロックファイルが `package.json` と食い違っていれば失敗する（[「`pnpm install`: ロックファイルどおりに入れる」](../basics/install.md)）。
- `cache: true` なら、ストアをロックファイルのハッシュをキーにしてキャッシュする。

ロックファイルがないときも失敗させたいなら、`require-lockfile: true` を渡す。何もしなければ、ロックファイルのないリポジトリでは `pnpm install` がロックファイルを作って成功してしまう。

## 変わったプロジェクトだけをテストする

ワークスペースのプルリクエストでは、変えたプロジェクトと、それに依存するプロジェクトだけをテストすれば足りることが多い。`--filter "...[<参照>]"` は、その参照から変更のあったプロジェクトと、それに依存するプロジェクトを選ぶ（[「`--filter` / `-r`: 対象のプロジェクトを選ぶ」](../workspace/filter.md)）。比べる相手のコミットが手元に要るので、`actions/checkout` で履歴を取ってくる。

```yaml
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0
      - uses: pnpm/setup@v3
        with:
          cache: true
      - run: pnpm --filter "...[origin/${{ github.base_ref }}]" test
```

## 脆弱性を調べるジョブ

`pnpm audit` は、勧告があると終了コード 1 で終わるので、そのままジョブを失敗させられる。依存を入れる必要はないので、`install: false` にする。

```yaml
  audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: pnpm/setup@v3
        with:
          install: false
      - run: pnpm audit --audit-level high
```

## 公開待ちとビルドスクリプト

CI でも、ロックファイルのバージョンは `minimumReleaseAge` と `trustPolicy` で確かめ直され、許可していない依存のビルドスクリプトがあればインストールは失敗する（[「依存から身を守る」](../security/README.md)）。CI で初めて失敗に気づかないように、`pnpm-workspace.yaml` の `allowBuilds` を含めてコミットしておく。

レジストリのトークンが要るときの設定は[「`.npmrc`: レジストリと認証」](../config/npmrc.md)にまとめた。

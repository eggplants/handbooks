# 基本的な使い方

pnpm を使う日の操作は、ほとんどが三つのコマンドで済む。依存を足す `pnpm add`、ロックファイルどおりに入れる `pnpm install`、スクリプトを実行する `pnpm run` である。

![pnpm add は package.json とロックファイルを書き換え、pnpm install はロックファイルから node_modules を作り、pnpm run は node_modules の上でスクリプトを動かす](../images/add-install-run.svg)

三つは、どのファイルを書き換えるかで分けると覚えやすい。`pnpm add` は `package.json` に依存を書き、選んだバージョンを `pnpm-lock.yaml` に記録し、`node_modules` も作り直す。`pnpm install` は `package.json` と `pnpm-lock.yaml` を読んで `node_modules` を作る。`pnpm run` はどれも書き換えず、`node_modules/.bin` を PATH に足してスクリプトを実行する。

リポジトリにコミットするのは `package.json` と `pnpm-lock.yaml`（あれば `pnpm-workspace.yaml` も）で、`node_modules` はコミットしない。`node_modules` は、これらのファイルからいつでも作り直せる。

この章の例では `hello` というプロジェクトを作り、依存の `debug` と、整形に使う `prettier` を足していく。

# スクリプトとコマンドを実行する

`pnpm prettier` と打ったとき、pnpm はそれを何として実行するのだろうか。`pnpm <名前>` の名前は pnpm のコマンドかもしれないし、`package.json` のスクリプトかもしれないし、依存が入れたコマンドかもしれない。pnpm は次の順に調べ、最初に見つかったものを実行する。

![pnpm に渡した名前は、pnpm のコマンド、package.json のスクリプト、node_modules/.bin のコマンドの順に探される](../images/run-lookup.svg)

1. pnpm のコマンド（`install`、`add`、`update` など）。ただし `clean`、`setup`、`deploy`、`rebuild`、`tasks` は、同じ名前のスクリプトがあればそちらを優先する。
2. `package.json` の `scripts`。`pnpm run <名前>` と同じになる。
3. `node_modules/.bin` のコマンドや、PATH にあるコマンド。`pnpm exec <名前>` と同じになる。

どれに当たるかをはっきりさせたいときは、`pnpm run` か `pnpm exec` を明示すればよい。スクリプトと pnpm のコマンドの名前がぶつかったときに pnpm のコマンドを使いたければ、`pnpm pm <名前>` と書く。

どの方法で実行しても、`node_modules/.bin` が PATH の先頭に足される。プロジェクトに入れたコマンドは、グローバルに入れなくても名前だけで動く。プロジェクトに入れていないコマンドを一度だけ動かしたいときは、`pnx` を使う。

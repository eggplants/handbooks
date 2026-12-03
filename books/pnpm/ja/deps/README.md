# 依存を足す・更新する・外す

`package.json` に `"chalk": "^4.1.0"` と書いてあるとき、プロジェクトが使っている `chalk` は何バージョンだろうか。`package.json` を見ただけでは分からない。`^4.1.0` は「4.1.0 以上で 5.0.0 未満」という範囲で、その中のどれを使うかを記録しているのは `pnpm-lock.yaml` である。

![package.json の範囲と、ロックファイルに記録した一つのバージョンと、レジストリにあるバージョン。install はロックファイルのまま、update は範囲の中の最新へ、update --latest は範囲の外の最新へ動かす](../images/range-lock.svg)

依存を扱うコマンドは、この二つのファイルのどちらを、どう動かすかで性格が分かれる。

| コマンド | `package.json` の範囲 | ロックファイルのバージョン |
|---|---|---|
| `pnpm install` | 変えない | 範囲を満たしていれば変えない |
| `pnpm add <pkg>` | 新しく書く | 範囲の中の最新を記録する |
| `pnpm update` | 下限を新しいバージョンに上げる | 範囲の中の最新に上げる |
| `pnpm update --latest` | 範囲を書き換える | `latest` タグのバージョンに上げる |
| `pnpm remove <pkg>` | 消す | 消す |

`chalk` 4.1.0 を使っているプロジェクトで、レジストリに 4.1.2 と 6.0.1 があるとしよう。`pnpm install` は何度実行しても 4.1.0 のままで、`pnpm update` は範囲の中で 4.1.2 に上げ、`pnpm update --latest` は範囲を越えて 6.0.1 に上げる。新しいバージョンを取り込むのは、いつも明示的に更新したときだけである。

依存の種類は npm と同じで、`package.json` の欄で分ける。

| 欄 | 使いどころ | `pnpm add` のオプション |
|---|---|---|
| `dependencies` | 実行時に要るもの | なし、`-P` |
| `devDependencies` | 開発やテストのときだけ要るもの | `-D` |
| `optionalDependencies` | 入らなくてもインストールを失敗させないもの | `-O` |
| `peerDependencies` | 使う側に入れてもらうもの（プラグインなど） | `--save-peer` |

`--save-peer` で足したパッケージは、`peerDependencies` に書かれるほか、手元で動かせるように `devDependencies` にも書かれる。

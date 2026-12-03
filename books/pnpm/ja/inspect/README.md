# 依存を調べる

`package.json` に書いた依存は三つでも、`node_modules` に入っているパッケージはその何倍もある。どれが何のために入っているのか、古くなっていないか、脆弱性は報告されていないか。こうした問いには、`node_modules` の中を歩き回らなくても、pnpm のコマンドが答える。

| 知りたいこと | コマンド |
|---|---|
| 何が入っているか | `pnpm list` |
| なぜ入っているか（誰が依存しているか） | `pnpm why <pkg>` |
| 新しいバージョンが出ていないか | `pnpm outdated` |
| 脆弱性が報告されていないか | `pnpm audit` |
| ライセンスは何か | `pnpm licenses list` |

`pnpm list` と `pnpm why` は依存の木を逆向きにたどる関係にある。`list` は依存する側から依存される側へ下り、`why` は依存される側から依存する側へ上る。

![pnpm list はプロジェクトから依存へ下り、pnpm why は依存からプロジェクトへ上る](../images/list-why.svg)

`pnpm outdated` と `pnpm audit` は、見つけたものがあると終了コード 1 で終わる。CI のジョブにそのまま置けば、古い依存や脆弱な依存があるときにジョブを失敗させられる。

この章の例のプロジェクトは `dependencies` に `chalk` 4.1.0 と `debug`、`devDependencies` に `prettier` を入れたものである。

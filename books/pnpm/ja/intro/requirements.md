# 動作環境

pnpm 12 は OS と CPU の組み合わせごとにビルドされた実行ファイルとして配布されている。公式のリリースにあるのは次の組み合わせである。

| OS | CPU |
|---|---|
| Linux（glibc） | x64、arm64、riscv64、ppc64le、s390x、loong64 |
| Linux（musl） | x64、arm64 |
| macOS | arm64、x64 |
| Windows | x64、arm64 |
| FreeBSD | x64 |
| NetBSD | x64 |
| Android | arm64、x64 |

musl 版は Alpine Linux のように glibc を持たないディストリビューション向けである。この表にない組み合わせでは pnpm 12 は動かない。その場合は JavaScript で書かれた pnpm 11 を使う。

## Node.js

pnpm 12 自身は Node.js なしで動く。ただし、プロジェクトの `scripts` や依存のビルドスクリプトは `node` で動くことが多いので、パッケージを入れて使うには、たいてい Node.js が要る。

Node.js は自分で入れてもよいし、pnpm に入れさせてもよい。pnpm はプロジェクトが指定したバージョンの Node.js をダウンロードして使える（[「`devEngines.runtime`: Node.js のバージョンを固定する」](../versions/runtime.md)）。

pnpm を npm のパッケージとして入れる場合は、入れるときにだけ Node.js が要る。`npm install -g pnpm` なら Node.js 18 以降、`npx get-pnpm` なら Node.js 22.13 以降である。入れたあとの pnpm は Node.js なしで動く。

## Git

Git のリポジトリを依存にするとき、pnpm は GitHub などのホストが用意するアーカイブをダウンロードできればそれを使い、できなければ `git` でクローンする。クローンするときには、PATH の通った場所に `git` が必要になる。npm レジストリのパッケージしか使わないなら、`git` はいらない。

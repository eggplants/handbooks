# Docker イメージを作る

`acme` のワークスペースから、`@acme/cli` だけを動かすイメージを作りたい。ソースを変えるたびに依存をダウンロードし直すと、ビルドが遅くなる。イメージには、`@acme/cli` が使わないアプリや開発ツールを入れたくない。

pnpm の二つのコマンドを組み合わせると、どちらも片付く。`pnpm fetch` はロックファイルだけを読んで依存をストアに取ってくるので、ソースより先に実行すれば、Docker のレイヤーのキャッシュがロックファイルを変えるまで効く。`pnpm deploy` は一つのプロジェクトとその依存だけを取り出す（[「`pnpm deploy`: 一つのプロジェクトを取り出す」](../workspace/deploy.md)）。

```dockerfile
# Dockerfile
FROM ghcr.io/pnpm/pnpm:12.23.0 AS base
RUN pnpm runtime set node 24.22.3 -g
WORKDIR /app

FROM base AS build
COPY pnpm-lock.yaml pnpm-workspace.yaml ./
RUN pnpm fetch
COPY . .
RUN pnpm install --offline --frozen-lockfile
RUN pnpm -r build
RUN pnpm --filter @acme/cli --prod deploy /out/cli

FROM base AS cli
WORKDIR /srv/cli
COPY --from=build /out/cli .
ENTRYPOINT ["node", "index.js"]
```

```text
# .dockerignore
node_modules
.git
```

各段階でしていることは次のとおりである。

1. `base`: pnpm の公式イメージ `ghcr.io/pnpm/pnpm` から始める。このイメージには pnpm と、ネイティブのアドオンのビルドに使う `node-gyp` が入っていて、Node.js は入っていない。`pnpm runtime set node -g` で、使う Node.js を入れる。
2. `build`: ロックファイルと `pnpm-workspace.yaml` だけを写して `pnpm fetch` を実行する。そのあとでソースを写し、`--offline` でネットワークに出ずに `node_modules` を組み立てる。ビルドしてから、`pnpm deploy` で `@acme/cli` を `/out/cli` に取り出す。
3. `cli`: 取り出した `/out/cli` だけを写す。ワークスペースのほかのプロジェクトや `devDependencies` は入らない。

`pnpm-workspace.yaml` は、`pnpm fetch` より前に写す。ワークスペースのパターンのほか、`allowBuilds` や `overrides` などの設定がここにあるので、写し忘れるとインストールの結果が変わったり、失敗したりする。`pnpm patch` を使っているなら、`patches` ディレクトリも同じところで写す。

ビルドして動かす。ビルドの記録は長いので、ここでは省く。

```console
$ docker build -t acme-cli --target cli .
$ docker run --rm acme-cli bob
[acme] hello, bob
$ docker run --rm --entrypoint ls acme-cli -A /srv/cli /srv/cli/node_modules
/srv/cli:
index.js
node_modules
package.json
pnpm-lock.yaml
pnpm-workspace.yaml

/srv/cli/node_modules:
.modules.yaml
.pnpm
.pnpm-workspace-state-v1.json
@acme
debug
```

イメージの `node_modules` には、`@acme/cli` が使う `@acme/greet`、`@acme/logger`、`debug` だけが入っている。

## イメージのタグと Node.js

`ghcr.io/pnpm/pnpm` には `12.23.0` のようなバージョンそのもののタグと、`12` のようにメジャーバージョンの最新を追うタグがある。Alpine Linux を元にしたものは `-alpine` が付く（`12-alpine`）。バージョンそのもののタグなら、ビルドのたびに中身が変わらない。

Node.js のバージョンは `pnpm runtime set` で渡す代わりに、`package.json` の `devEngines.runtime` に書いておいてもよい（[「`devEngines.runtime`: Node.js のバージョンを固定する」](../versions/runtime.md)）。そのときは `pnpm install` が書かれたバージョンの Node.js を入れるので、Dockerfile に Node.js のバージョンを書かなくて済む。

自分で選んだ Node.js のイメージ（`node:24-slim` など）を使うなら、そこに pnpm を写す。

```dockerfile
FROM node:24-slim
COPY --from=ghcr.io/pnpm/pnpm:12.23.0 /opt/pnpm /opt/pnpm
RUN for bin in pnpm pn pnpx pnx; do ln -s "/opt/pnpm/$bin" "/usr/local/bin/$bin"; done
```

`/opt/pnpm` には pnpm の実行ファイルのほかに、ネイティブのアドオンをビルドするための `node-gyp` も入っているので、ディレクトリごと写す。Alpine Linux のイメージに写すときは、`12.23.0-alpine` のように musl 版のイメージから写す。

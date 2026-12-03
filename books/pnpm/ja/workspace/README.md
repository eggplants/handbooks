# ワークスペース

ライブラリとそれを使うアプリを一つのリポジトリで育てていると、ライブラリを直すたびに公開して、アプリ側で更新して、という手間が煩わしくなる。ワークスペースは一つのリポジトリの中の複数のプロジェクトを、まとめてインストールし、互いに依存させ、まとめてスクリプトを実行する仕組みである。

この章では `acme` という組織のリポジトリを例にする。`packages` の下に二つのライブラリ、`apps` の下に二つのアプリがある。

```text
acme
├── package.json
├── pnpm-workspace.yaml
├── packages
│   ├── greet      @acme/greet
│   └── logger     @acme/logger
└── apps
    ├── cli        @acme/cli（@acme/greet と @acme/logger を使う）
    └── web        @acme/web（@acme/greet を使う）
```

ワークスペースのルートには `pnpm-workspace.yaml` を置き、`packages` にプロジェクトのディレクトリをパターンで並べる。

```yaml
packages:
  - packages/*
  - apps/*
```

![apps/cli と apps/web は、packages/greet や packages/logger を、レジストリを通さずにシンボリックリンクで使う](../images/workspace.svg)

ワークスペースではどのプロジェクトのディレクトリで `pnpm install` を実行しても、すべてのプロジェクトの依存がまとめて入る。ロックファイルはルートに一つだけで、すべてのプロジェクトの依存がそこに記録される。外部の依存は仮想ストアをルートの `node_modules/.pnpm` で共有し、ワークスペースの中のパッケージどうしはシンボリックリンクでつながる。

```console
$ pnpm list -r --depth 0
Legend: production dependency, optional only, dev only

@acme/cli@1.0.0 /home/alice/acme/apps/cli
│
│   dependencies:
├── @acme/greet@link:../../packages/greet
├── @acme/logger@link:../../packages/logger
└── debug@4.4.3

@acme/web@1.0.0 /home/alice/acme/apps/web
│
│   dependencies:
├── @acme/greet@link:../../packages/greet
└── debug@4.4.3

5 packages in 5 projects
```

ルートの `package.json` もワークスペースのプロジェクトの一つとして数えられる（`5 projects` の残りの一つ）。ルートには、リポジトリ全体で使う開発ツールや、全プロジェクトを相手にするスクリプトを書くことが多い。例の `acme` のルートにはすべてのプロジェクトをビルドするスクリプトを書いた。

```json
{
  "name": "acme",
  "private": true,
  "scripts": {
    "build": "pnpm -r build"
  }
}
```

pnpm の設定もルートの `pnpm-workspace.yaml` に `packages` と並べて書く。npm や Yarn のワークスペースから移るときは、ルートの `package.json` に `workspaces` 欄があれば、最初の `pnpm install` が同じパターンで `pnpm-workspace.yaml` を作る。

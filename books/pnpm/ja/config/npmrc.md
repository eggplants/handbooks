# `.npmrc`: レジストリと認証

社内のパッケージを、npm レジストリとは別のレジストリから入れたい。`@acme` のスコープのパッケージだけを `https://npm.example.com/` から取るなら、`.npmrc` に次のように書く。この行は npm と同じ書き方で、pnpm 12 もプロジェクトの `.npmrc` から読む。

```ini
@acme:registry=https://npm.example.com/
```

既定のレジストリを丸ごと替えるなら、`registry=https://npm.example.com/` と書く。

## トークンはリポジトリの外に置く

レジストリのトークンはプロジェクトの `.npmrc` に書かない。プロジェクトの `.npmrc` に環境変数を使って書いても、pnpm はそれを展開せず、警告を出して無視する。

```console
$ pnpm install
[WARN] Ignored project-level auth setting "//npm.example.com/:_authToken": environment variables are not expanded in repository-controlled registry credentials. See https://pnpm.io/npmrc
```

プロジェクトの `.npmrc` はリポジトリといっしょに配られるので、悪意のあるリポジトリが `.npmrc` に自分のレジストリの URL を書き、CI のトークンを送らせることができてしまう。pnpm はそれを防ぐために、リポジトリにある認証の設定では環境変数を展開しない。

トークンは次のどれかに置く。

| 置き場所 | 書き方 |
|---|---|
| `pnpm login` | 対話でログインし、トークンを `~/.config/pnpm/auth.ini` に保存する |
| `~/.npmrc` | `//npm.example.com/:_authToken=${NPM_TOKEN}`。ユーザーのファイルなので、環境変数が展開される |
| `pnpm config set` | `pnpm config set //npm.example.com/:_authToken "$NPM_TOKEN"` で `auth.ini` に書く |
| 環境変数 | `env "pnpm_config_//npm.example.com/:_authToken=$NPM_TOKEN" pnpm install` |

認証の設定はプロジェクトの `.npmrc`、`~/.config/pnpm/auth.ini`、`~/.npmrc` の順に探され、前にあるものが勝つ。npm のために `~/.npmrc` に書いたトークンは、そのまま pnpm でも使える。

## GitHub Actions の場合

GitHub Actions の `actions/setup-node` に `registry-url` を渡すと、ユーザーの `.npmrc` が書かれ、`NODE_AUTH_TOKEN` の値がトークンとして使われる。pnpm はそのファイルを読むので、npm と同じ設定で動く。

```yaml
- uses: actions/setup-node@v7
  with:
    node-version: 24
    registry-url: https://npm.example.com/
- run: pnpm install --frozen-lockfile
  env:
    NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}
```

## `pnpm-workspace.yaml` の `registries`

pnpm 12 はレジストリへの振り分けを `pnpm-workspace.yaml` の `registries` にも書ける。こちらは URL をキーにして、そのレジストリに振り分けるスコープを並べる。

```yaml
registries:
  https://npm.example.com/:
    scopes: ["@acme"]
```

`pnpm-workspace.yaml` はコミットするファイルなので、`registries` にトークンを書くことはできない。書こうとするとエラーになる。

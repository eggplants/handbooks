# `mise.local.toml` と `MISE_ENV`: 人と環境で設定を分ける

チームで `mise.toml` を共有すると、二種類の「自分だけ変えたい」が出てくる。一つは人による違いで、自分のデータベースの接続先や、試してみたい新しいバージョンである。もう一つは環境による違いで、開発と本番で変わる値である。前者には `mise.local.toml` を、後者には `MISE_ENV` を使う。

## `mise.local.toml`: 自分だけの上書き

`mise.local.toml` は、同じディレクトリの `mise.toml` より強い。`mise use` に `--env local` を付けると、このファイルに書かれる。

```console
$ mise use --env local node@26
mise by @jdx – installing 1 tool
mise ⇢ node@26.13.1  2ms · already installed
mise ████████████████ 1/1 · installed 0 tools · 1 already installed in 2ms
mise ~/src/hello/mise.local.toml tools: node@26.13.1
$ cat mise.local.toml
[tools]
node = "26"
```

`mise.toml` は `24` のままで、自分の環境でだけ 26 が使われる。

```console
$ mise config ls
~/.config/mise/config.toml   node
~/src/hello/mise.toml        node, ripgrep
~/src/hello/mise.local.toml  node
$ mise ls --current
node     26.13.1  ~/src/hello/mise.local.toml  26
ripgrep  16.0.0   ~/src/hello/mise.toml        latest
```

環境変数も同じように書ける。

```console
$ mise set --env local DATABASE_URL=postgres://localhost/hello
$ cat mise.local.toml
[tools]
node = "26"

[env]
DATABASE_URL = "postgres://localhost/hello"
```

**`mise.local.toml` は、名前が決まっているだけで、自動で Git から外れるわけではない。** `.gitignore` に `mise.local.toml` と `mise.*.local.toml` を足しておく。暗号化もされないので、ここに書いた秘密の値は平文でディスクに置かれる。

## `MISE_ENV`: 環境ごとの設定

`mise.<名前>.toml` というファイルはその名前の環境を選んだときにだけ読まれる。本番用の値を `mise.production.toml` に書く。

```console
$ cat mise.production.toml
[env]
NODE_ENV = "production"
```

環境は `-E` オプションか、環境変数 `MISE_ENV` で選ぶ。

```console
$ mise exec -- sh -c 'echo $NODE_ENV'
development
$ mise -E production exec -- sh -c 'echo $NODE_ENV'
production
$ MISE_ENV=production mise run hello
[hello] $ node -e "console.log(process.version, process.env.NODE_ENV)"
v24.22.3 production
```

環境を選んでも、`mise.toml` は読まれる。環境のファイルはその上に重なる。

```console
$ mise -E production config ls
~/.config/mise/config.toml        node
~/src/hello/mise.toml             node, ripgrep
~/src/hello/mise.production.toml  (none)
```

環境はカンマで区切って複数選べる（`MISE_ENV=ci,test`）。同じ値を両方が設定していれば、あとに書いた環境のものが使われる。

**`MISE_ENV` を選んでも、`NODE_ENV` のようなアプリケーションの変数が自動で変わるわけではない。** mise が変えるのは、読み込む設定ファイルだけである。アプリケーションに伝えたい値は上の例のように、環境のファイルの `[env]` に書く。

環境のファイルに書き込むには、サブコマンドの `--env` を使う。

```console
$ mise set --env staging API_BASE=https://staging.example.com
$ cat mise.staging.toml
[env]
API_BASE = "https://staging.example.com"
```

`mise` の直後に書く `-E` は読み込むファイルを選ぶだけで、書き込む先は変えない。

## ファイルの強さの順番

一つのディレクトリの中では、次の順に強い。

| ファイル | 用途 |
|---|---|
| `mise.<環境>.local.toml` | ある環境での、自分だけの上書き |
| `mise.local.toml` | 自分だけの上書き |
| `mise.<環境>.toml` | ある環境の、共有の設定 |
| `mise.toml` | 共有の設定 |

`mise.local.toml` は、コミットされた `mise.production.toml` より強い。本番の環境を選んでいても、自分の `mise.local.toml` の値が使われる。ある環境でだけ自分の値を使いたいときは、`mise.production.local.toml` に書く。

## 既定の環境を決める

`mise.toml` の中では環境を選べない。環境の選択がどの設定ファイルを読むかを決めるからである。毎回 `-E` を付けたくないときは、`.miserc.toml` に書く。mise はこのファイルをほかの設定より先に読む。

```toml
# .miserc.toml に書く
env = ["development"]
```

自分だけの選択は `.miserc.local.toml` に、そのマシン全体の選択は `~/.config/mise/miserc.local.toml` に書く。

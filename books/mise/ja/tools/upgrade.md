# `mise outdated` / `mise upgrade`: 新しくする

mise は一度インストールしたバージョンを使い続ける。新しいパッチリリースが出ても、指定に合うものが手元にあるかぎり、そちらが使われる。環境が勝手に変わらないのは利点だが、放っておくと古いままになる。新しくするのは自分で決めて行う。

## `mise outdated`: 新しいバージョンがあるかを調べる

`~/src/api` の `node = "22"` に対して、手元には 22.23.4 が入っているとする。

```console
$ mise ls --current node
node  22.23.4  ~/src/api/mise.toml  22
$ mise outdated
node  22  22.23.4  22.23.5 ~/src/api/mise.toml
```

列は左から、ツール、設定の指定、いまのバージョン、指定の範囲で最新のバージョン、設定ファイルである。`22` という指定の範囲に、22.23.5 があることが分かる。

指定の範囲を超えた新しいバージョンは、`--bump` を付けると表示される。

```console
$ mise outdated --bump
node  22   22.23.4  26   26.13.1 ~/src/api/mise.toml
jq    1.7  1.7      1.8  1.8.2   ~/src/api/mise.toml
```

四列目は更新したときに設定に書かれる指定である。

## `mise upgrade`: 指定の範囲で新しくする

`mise upgrade` は、指定の範囲で最新のバージョンをインストールする。`mise.toml` は書き換えない。先に `--dry-run` で確かめられる。

```console
$ mise upgrade --dry-run
mise WARN  newer npm:prettier release 3.10.2 (released 2026-12-03, eligible 2026-12-10 17:35 JST) ignored by minimum_release_age (7d); latest eligible release is 3.10.1
Would schedule node@22.23.4 for pruning after 24h
Would install node@22.23.5
```

ツールの名前を渡すと、そのツールだけを更新する。渡さなければ、設定にあるすべてのツールが対象になる。

```console
$ mise upgrade node
mise by @jdx – installing 1 tool
mise node@22.23.5 v22.23.5
mise node@22.23.5 10.9.9
mise ✓ node@22.23.5  999ms  node-v22.23.5-linux-x64.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 999ms

Upgraded 1 tool:
  node 22.23.4 → 22.23.5
```

（出力のうち、バージョンを解決している途中の行は省いた。）

置き換えられた古いバージョンは、すぐには消されない。動いているプログラムが使っているかもしれないためで、しばらくしてから消される予定として記録される。

```console
$ mise ls node
node  22.23.4 (pruned in 1d)
node  22.23.5                 ~/src/api/mise.toml  22
node  24.22.3
node  26.13.1
```

すぐに消したいときは `--prune` を、残したいときは `--no-prune` を付ける。

プロジェクトにロックファイルがあれば、`mise upgrade` は `mise.lock` の記録も新しいバージョンに書き換える。

## `--bump`: 指定そのものを上げる

メジャーバージョンを上げるときのように、指定を書き換えたいときは `--bump` を付ける。

```console
$ mise upgrade --bump jq
mise by @jdx – installing 1 tool
mise ✓ jq@1.8.2  1.4s  jq-linux-amd64
mise ████████████████ 1/1 · installed 1 tool in 1.4s

Upgraded 1 tool:
  jq 1.7 → 1.8.2
$ cat mise.toml
[tools]
node = "22"
jq = "1.8"
"npm:prettier" = "latest"
"github:casey/just" = "latest"
```

書き換えられた指定は元と同じ細かさになる。`1.7` は `1.8` に、`22` なら `26` に、`22.23.4` のような完全なバージョンなら最新の完全なバージョンになる。

## `minimum_release_age`: 公開直後のバージョンを避ける

上の `--dry-run` の警告は、prettier 3.10.2 が見つかったが、公開から日が浅いので選ばなかった、と言っている。mise は指定からバージョンを選ぶときに、公開されて間もないものを候補から外す。悪意のあるリリースが公開されても、気づかれて取り下げられるまでの時間を置くためである。

何も設定しなければ、外されるのは公開から 24 時間以内のバージョンである。この期間は `minimum_release_age` で変えられる。本書の実行例はこれを 7 日にした環境で動かしている。

```console
$ mise settings set minimum_release_age 7d
```

`7d` のような期間のほかに、`2026-06-01` のような日付も書ける。`0s` にすると、この仕組みを使わない。

外されるのは、`24` や `latest` のように、mise がバージョンを選ぶ場面だけである。次のものには影響しない。

- `node@24.23.0` のように、完全なバージョンを書いた指定
- ロックファイルに記録されたバージョン
- すでにインストールされていて、指定に合うバージョン

期間はツールごとにも決められる。セキュリティの検査ツールのように、新しいバージョンを早く使いたいものは、そのツールだけ短くする。

```toml
[settings]
minimum_release_age = "7d"

[tools.trivy]
version = "latest"
minimum_release_age = "1d"
```

**公開日が分からないバージョンは、外されない。** バックエンドが公開日を取得できないツールでは、mise はそのバージョンをインストールし、期間を確かめられなかったという警告を出す。

## `mise self-update`: `mise` 自身を新しくする

`mise upgrade` が更新するのはツールで、mise 自身ではない。インストールスクリプトで入れた mise は `mise self-update` で、パッケージマネージャーで入れた mise はそのパッケージマネージャーで更新する。`mise self-update` も、公開直後のリリースを避ける。

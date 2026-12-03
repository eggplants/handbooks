# バックエンド: `npm:` や `github:` から入れる

`mise use ripgrep` と書いたとき、mise は ripgrep をどこから取ってくるのだろうか。Node.js なら nodejs.org、Python なら python.org というように、取得元はツールごとに違う。mise は取得元ごとのインストールの仕組みをバックエンドと呼び、ツールの名前からバックエンドを引く対応表をレジストリと呼んでいる。

![短い名前がレジストリでバックエンド付きの名前に変わり、バックエンドが取得元からツールを入れる](../images/backends.svg)

## レジストリ: 短い名前からバックエンドを引く

`mise registry <名前>` は、その名前に対応するバックエンドを表示する。

```console
$ mise registry jq
aqua:jqlang/jq asdf:mise-plugins/asdf-jq
$ mise registry ripgrep
aqua:BurntSushi/ripgrep asdf:https://gitlab.com/wt0f/asdf-ripgrep cargo:ripgrep
```

`バックエンド:場所` の形がバックエンドを明示したツールの名前である。複数並んでいるときは、左から順に、その環境で使えるものが選ばれる。jq は `aqua` バックエンドで、GitHub の `jqlang/jq` のリリースから取得される。

対象バージョンのレジストリには、1079 の名前が登録されている。名前が分からないときは、`mise search` で説明文も含めて探せる。

```console
$ mise search format | head -5
clang-format         format C/C++/Java/JavaScript/JSON/Objective-C/Protobuf/C# code. https://github.com/clang-format
google-java-format   Reformats Java source code to comply with Google Java Style. https://github.com/google/google-java-format
swiftformat          A command-line tool and Xcode Extension for formatting Swift code. https://github.com/nicklockwood/SwiftFormat
terraform-validator  A norms and conventions validator for Terraform. https://github.com/thazelart/terraform-validator
```

## バックエンドの種類

対象バージョンには、次のバックエンドがある。

| バックエンド | 取得元 | 例 |
|---|---|---|
| `core` | mise 自身が入れ方を知っている言語処理系 | `node`、`python`、`go`、`ruby`、`java`、`rust` |
| `aqua` | aqua のレジストリに登録されたツール。リリースの実行ファイルを取得し、チェックサムや署名を検証する | `aqua:jqlang/jq` |
| `github`、`gitlab`、`forgejo` | リポジトリのリリースに添付された実行ファイル | `github:casey/just` |
| `npm` | npm のパッケージ | `npm:prettier` |
| `pypi` | PyPI のパッケージ | `pypi:ruff` |
| `cargo` | crates.io のクレート | `cargo:ripgrep` |
| `go` | Go のモジュール | `go:github.com/x-motemen/ghq` |
| `gem` | RubyGems のパッケージ | `gem:rubocop` |
| `http`、`s3` | URL や S3 に置かれたファイル | |
| `asdf`、`vfox` | asdf と vfox のプラグイン | |

このほかに、`conda`、`dotnet`、`spm`、`packslip`、`spinel` がある。`mise backends ls` で一覧できる。`ubi` も残っているが、使うと「2027.1.0 で削除されるので `github` を使うように」という警告が出る。

## バックエンドを指定して入れる

レジストリに名前がないツールも、バックエンドを付けて書けばインストールできる。npm のパッケージである prettier を入れる。

```console
$ mise use npm:prettier
mise by @jdx – installing 1 tool
mise ✓ npm:prettier@3.10.1  1.2s
mise ████████████████ 1/1 · installed 1 tool in 1.2s
mise ~/src/api/mise.toml tools: npm:prettier@3.10.1
$ mise exec -- prettier --version
3.10.1
```

`npm:` のツールは、プロジェクトの `node_modules` ではなく、ほかのツールと同じ mise の置き場所にインストールされる。`npm install -g` の代わりになるが、バージョンはプロジェクトごとに決められる。インストールは mise に組み込まれたインストーラーが行うので、`npm` コマンドは使われない。ただし prettier を動かすには Node.js が要るので、同じ `mise.toml` に `node` も書いておく。mise が `node` を自動で足すことはない。

GitHub のリリースに実行ファイルを置いているツールは、`github:オーナー/リポジトリ` で入れられる。

```console
$ mise use github:casey/just
mise by @jdx – installing 1 tool
mise ✓ github:casey/just@1.59.0  696ms  just-1.59.0-x86_64-unknown-linux-musl.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 697ms
mise ~/src/api/mise.toml tools: github:casey/just@1.59.0
$ mise exec -- just --version
just 1.59.0
```

mise はリリースに添付されたファイルの名前から、いまの OS と CPU に合うものを選んでいる。

`mise.toml` では、`:` を含む名前は引用符で囲まれる。

```console
$ cat mise.toml
[tools]
node = "22"
jq = "1.7"
"npm:prettier" = "latest"
"github:casey/just" = "latest"
```

## どのバックエンドを選ぶか

同じツールを複数のバックエンドから入れられることは多い。ripgrep なら、`aqua` はビルド済みの実行ファイルを取得し、`cargo` はソースからビルドする。次の順に考えるとよい。

1. レジストリに名前があれば、短い名前で書く。レジストリは推奨するバックエンドを先に並べている。
2. なければ、`github:` などリリースの実行ファイルを取得するバックエンドを使う。ビルドがいらないので速い。
3. 言語のパッケージとして配られているツールは、`npm:`、`pypi:`、`cargo:` などを使う。多くの場合、その言語の処理系も必要になる。

`mise tool` は、ツールがどのバックエンドで入っているかを表示する。

```console
$ mise tool github:casey/just
Backend:            github:casey/just
Installed Versions: 1.59.0
Active Version:     1.59.0
Requested Version:  latest
Config Source:      ~/src/api/mise.toml
Tool Options:       [none]
Security:           checksum (sha256)
```

**バックエンドが違えば、mise は別のツールとして扱う。** `just`（レジストリの名前で、`aqua` から入る）と `github:casey/just` は、同じ実行ファイルを入れるが、設定のキーもインストール先も別になる。チームの中ではどちらの書き方を使うかをそろえておく。

# `usage`: 引数とフラグを受け取る

タスクに引数を渡すいちばん簡単な方法は、コマンドの末尾に足されるのに任せることだった。しかし、デプロイ先のように、決まった値しか受け付けたくない引数もある。`$1` を自分で検査するシェルスクリプトを書くことになるが、ヘルプと補完までは手が回らない。

mise のタスクは引数とフラグの定義を `usage` として持てる。定義があれば、mise が引数を検証し、`--help` を作り、値を環境変数としてタスクに渡す。

## TOML タスクに `usage` を書く

```toml
[tasks.deploy]
description = "Deploy to an environment"
usage = '''
arg "<target>" help="Where to deploy" {
  choices "staging" "production"
}
flag "--dry-run" help="Print what would happen"
'''
run = 'echo "deploying to $usage_target (dry_run=${usage_dry_run:-false})"'
```

`usage` の中身は TOML ではなく、KDL という書式で書かれた定義である。`arg` が位置引数、`flag` がフラグを表す。

```console
$ mise run deploy staging --dry-run
[deploy] $ echo "deploying to $usage_target (dry_run=${usage_dry_run:-false})"
deploying to staging (dry_run=true)
```

## 値は `usage_` で始まる環境変数に入る

引数とフラグの値は、`usage_<名前>` という環境変数としてタスクに渡る。名前の中の `-` は `_` に変わるので、`--dry-run` は `usage_dry_run` になる。

- 値を取らないフラグは指定されると `true` になる。指定されなければ、変数は設定されない。上の例で `${usage_dry_run:-false}` と書いているのはそのためである。
- 省略できる引数は、省略されると変数が設定されない。

環境変数なので、bash 以外の言語で書いたファイルタスクからも同じように読める。

## 検証とヘルプ

`choices` にない値を渡すと、タスクは実行されずにエラーになる。

```console
$ mise run deploy dev
mise ERROR failed to validate task deploy
mise ERROR Invalid choice for arg target: dev, expected one of staging, production
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

`--help` は、定義から作られる。

```console
$ mise run deploy --help
Deploy to an environment

Usage: deploy [--dry-run] <target>

Arguments:
  <target>  Where to deploy
            [possible values: staging, production]

Flags:
      --dry-run  Print what would happen
  -h, --help     Print help

```

シェルの補完を入れていれば、タスクの名前に続けて、フラグと `choices` の値も補完される。

## ファイルタスクでは `#USAGE` に書く

ファイルタスクでは同じ定義を `#USAGE` で始まるコメントに、一行ずつ書く。[「ファイルタスク: スクリプトをタスクにする」](file.md)の `greet` には、次の二行があった。

```sh
#USAGE arg "<name>" help="Who to greet"
#USAGE flag "-s --shout" help="Upper-case the greeting"
```

```console
$ mise run greet --shout alice
[greet] $ ~/src/hello/mise-tasks/greet --shout alice
HELLO, ALICE!
$ mise run greet
mise ERROR failed to validate task greet
mise ERROR Missing required arg: <name>
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

必須の引数を省くと、スクリプトが動く前にエラーになる。スクリプトの中で引数の数を数える必要はない。

## 定義の書き方

よく使う書き方をまとめる。

| 定義 | 意味 |
|---|---|
| `arg "<name>"` | 必須の位置引数 |
| `arg "[name]"` | 省略できる位置引数 |
| `arg "<files>" var=#true` | 一つ以上の値をまとめて受け取る引数 |
| `flag "-v --verbose"` | 値を取らないフラグ。短い形と長い形を並べる |
| `flag "--region <region>"` | 値を取るフラグ |
| `default="us-east-1"` | 省略されたときの値 |
| `env="AWS_REGION"` | 指定されなければ、この環境変数の値を使う |
| `help="..."` | ヘルプに出る説明 |

`default` と `env` は `flag "--region <region>" default="us-east-1" env="AWS_REGION"` のように、`arg` や `flag` の行に続けて書く。`choices` は、波括弧の中に書く。

`var=#true` で受け取った値は `a 'b c'` のように、シェルの引用符を付けた一つの文字列として渡される。

## `usage` を書かないとき

`usage` のないタスクでは、タスクの名前のあとの引数がそのままコマンドの末尾に足される。テストランナーにファイル名を渡すような、右から左へ流すだけの引数にはこれで足りる。

`usage` を書いたタスクでは、値は環境変数で渡り、コマンドの末尾には足されない。上の `deploy` の `run` が、`$usage_target` を自分で使っているのはそのためである。

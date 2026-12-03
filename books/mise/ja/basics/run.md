# `mise run`: タスクを実行する

テストはどのコマンドで走らせるのか。ビルドの前に何を実行するのか。こうした手順は README に書かれることが多いが、文章の手順は実行できないので、古くなっても誰も気づかない。mise では手順を `mise.toml` の `[tasks]` にタスクとして書き、`mise run` で実行する。

## 題材を用意する

タスクから呼び出すものがいるので、関数を一つと、そのテストを置く。

```console
$ cat package.json
{
  "name": "hello",
  "type": "module"
}
$ cat src/greet.js
export function greet(name) {
  return `Hello, ${name}!`;
}
$ cat test/greet.test.js
import assert from "node:assert/strict";
import { test } from "node:test";
import { greet } from "../src/greet.js";

test("greet", () => {
  assert.equal(greet("alice"), "Hello, alice!");
});
```

テストには Node.js に組み込みのテストランナーを使うので、依存するパッケージはない。

## タスクを書く

`mise.toml` の末尾に、タスクを二つ足す。

```toml
[tasks.test]
description = "Run the tests"
run = "node --test"

[tasks.hello]
description = "Print the Node.js version and NODE_ENV"
run = 'node -e "console.log(process.version, process.env.NODE_ENV)"'
```

`[tasks.<名前>]` がタスクの定義で、`run` に実行するコマンドを書く。`description` は一覧に出る説明である。

## タスクを実行する

```console
$ mise run hello
[hello] $ node -e "console.log(process.version, process.env.NODE_ENV)"
v24.22.3 development
```

一行目は、mise が実行したコマンドである。二行目がその出力で、Node.js のバージョンは `[tools]` の指定どおり、`NODE_ENV` は `[env]` の値になっている。タスクは `mise exec` と同じ環境の中で実行される。必要なツールがインストールされていなければ、`mise run` が先にインストールする。

テストも同じように実行できる。

```console
$ mise run test
[test] $ node --test
✔ greet (0.627908ms)
ℹ tests 1
ℹ suites 0
ℹ pass 1
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 61.43372
```

## タスクを一覧する

```console
$ mise tasks ls
hello  Print the Node.js version and NODE_ENV
test   Run the tests
```

初めて触るプロジェクトでは、まずこの一覧を見れば、何ができるかが分かる。

## `run` を省く

タスクの名前が mise のサブコマンドと重ならなければ、`run` を省いて `mise <タスク>` と書ける。

```console
$ mise hello
[hello] $ node -e "console.log(process.version, process.env.NODE_ENV)"
v24.22.3 development
```

スクリプトや CI の設定には、省かずに `mise run hello` と書くほうがよい。mise に同じ名前のサブコマンドが増えると、省いた形はサブコマンドのほうを呼ぶようになるためである。

## ここまでの設定を確かめる

`mise config ls` は、いまのディレクトリで読み込まれている設定ファイルを一覧する。

```console
$ mise config ls
~/src/hello/mise.toml  node, ripgrep
```

ここまでで、`mise.toml` は次の内容になった。ツール、環境変数、タスクが一つのファイルにそろっている。

```toml
[tools]
node = "24"
ripgrep = "latest"

[env]
NODE_ENV = "development"

[tasks.test]
description = "Run the tests"
run = "node --test"

[tasks.hello]
description = "Print the Node.js version and NODE_ENV"
run = 'node -e "console.log(process.version, process.env.NODE_ENV)"'
```

タスクどうしの依存、引数、ファイルに分けたタスクは、第 2 部の[「タスク」](../tasks/README.md)の章で扱う。

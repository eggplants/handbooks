# `terraform test`: 設定をテストする

設定を書き換えたあとで、期待した値になっているか、不正な入力が拒まれるかを、確かめたいことがある。`terraform plan` の出力を目で読む代わりに、期待を書いたファイルを用意して、`terraform test` に確かめさせられる。

テストは `.tftest.hcl`（JSON で書くときは `.tftest.json`）という拡張子のファイルに書く。Terraform は設定のルートのディレクトリと、`tests` ディレクトリから、このファイルを探す。ファイルの中に、`run` ブロックを並べる。`run` ブロックがテストの一つの段階である。

## テスト対象の設定を用意する

入力変数 `env` から、名前を組み立てる設定を使う。`env` には、空でないことを求める `validation` を付けた。

```console
$ mkdir test-demo
$ cd test-demo
$ mkdir tests
```

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}

variable "env" {
  type = string

  validation {
    condition     = length(var.env) > 0
    error_message = "env must not be empty."
  }
}

locals {
  name = "app-${var.env}"
}

resource "terraform_data" "app" {
  input = local.name
}

resource "random_pet" "pet" {}

output "name" {
  value = local.name
}

output "pet" {
  value = random_pet.pet.id
}
```

## 最初のテスト

テストを三つ書く。

```hcl
variables {
  env = "dev"
}

run "name_is_built_from_env" {
  command = plan

  assert {
    condition     = output.name == "app-dev"
    error_message = "name must be app-<env>"
  }
}

run "app_input_is_the_name" {
  assert {
    condition     = terraform_data.app.output == "app-dev"
    error_message = "unexpected output"
  }
}

run "empty_env_is_rejected" {
  command = plan

  variables {
    env = ""
  }

  expect_failures = [var.env]
}
```

ファイルの先頭の `variables` ブロックはすべての `run` に共通の変数の値である。`run` ブロックの中の `variables` はその `run` だけで、値を上書きする。

`command` は、`plan` か `apply` で、省くと `apply` になる。`plan` の `run` は計画だけを作る。`apply` の `run` は実際にリソースを作る。

`assert` ブロックの `condition` が `true` なら、検査は通る。`false` なら、`error_message` が、失敗として報告される。

`expect_failures` は、「この検査が失敗すること」を期待する指定である。ここでは、`var.env` の `validation` が失敗することを、期待している。失敗が起きれば、テストは通る。

```console
$ terraform test -no-color
tests/main.tftest.hcl... in progress
  run "name_is_built_from_env"... pass
  run "app_input_is_the_name"... pass
  run "empty_env_is_rejected"... pass
tests/main.tftest.hcl... tearing down
tests/main.tftest.hcl... pass

Success! 3 passed, 0 failed.
```

三つの `run` が順に実行された。最後の `tearing down` は `apply` の `run` で作ったリソースを、削除している段階である。

`terraform test` は、状態を、ディレクトリに残さない。

```console
$ ls
main.tf  tests
```

## テストが失敗したとき

期待する値を、わざと間違えて、失敗の出方を見る。テストファイルを一つ足して、`-filter` で、そのファイルだけを実行する。`terraform test` は、`-filter` がなければ、設定のルートと `tests` の中の、すべてのテストファイルを実行する。

```hcl
variables {
  env = "dev"
}

run "name_is_built_from_env" {
  command = plan

  assert {
    condition     = output.name == "app-prod"
    error_message = "name must be app-<env>"
  }
}
```

```console
$ terraform test -filter=tests/fail.tftest.hcl -no-color
tests/fail.tftest.hcl... in progress
  run "name_is_built_from_env"... fail

Error: Test assertion failed

  on tests/fail.tftest.hcl line 9, in run "name_is_built_from_env":
   9:     condition     = output.name == "app-prod"
    ├────────────────
    │ Diff:
    │ --- actual
    │ +++ expected
    │ - "app-dev"
    │ + "app-prod"


name must be app-<env>
tests/fail.tftest.hcl... tearing down
tests/fail.tftest.hcl... fail

Failure! 0 passed, 1 failed.
```

どの `condition` が失敗したかが出る。`==` で書いた `condition` では、左辺が `actual`、右辺が `expected` として、`Diff` に出る。この例では、左辺が実際の値なので、`actual` が実際の値、`expected` が期待した値になる。`contains()` のように関数で書いた `condition` には、`Diff` が出ない。失敗があると、終了コードは、0 以外になる。

```console
$ terraform test -filter=tests/fail.tftest.hcl -no-color > /dev/null 2>&1; echo $?
1
```

## 計画の段階で検査できないもの

`command = plan` の `run` では `apply` のあとでなければ決まらない値を、`condition` に使えない。`random_pet` の `id` は作ってみるまで分からない。

```hcl
variables {
  env = "dev"
}

run "unknown_in_plan" {
  command = plan

  assert {
    condition     = output.pet == "x"
    error_message = "pet"
  }
}
```

```console
$ terraform test -filter=tests/unknown.tftest.hcl -no-color | sed -n '/^Error/,/^tests/p'

Error: Unknown condition value

  on tests/unknown.tftest.hcl line 9, in run "unknown_in_plan":
   9:     condition     = output.pet == "x"
    ├────────────────
    │ output.pet is a string

Condition expression could not be evaluated at this time. This means you have
executed a `run` block with `command = plan` and one of the values your
condition depended on is not known until after the plan has been applied.
Either remove this value from your condition, or execute an `apply` command
from this `run` block. Alternatively, if there is an override for this value,
you can make it available during the plan phase by setting `override_during =
plan` in the `override_` block.
```

メッセージは対処を案内している。`condition` から、その値を外すか、`apply` の `run` で検査する。差し替えた値（次の節の `override_` ブロック）なら、`override_during = plan` を付けると、計画の段階から使える、とも書かれている。

## 本物を作らずにテストする

`terraform test` は、既定では実際にリソースを作る。プロバイダーの API を呼ぶ設定では、テストのたびに、実物が作られて、消される。実物を作らずに、設定の組み立てだけを確かめたいときは、**モック**を使う。

`mock_provider` ブロックはプロバイダーを、偽物に置き換える。偽物のプロバイダーはリソースを作っても、実物には何もしない。計算で決まる属性には、`mock_resource` の `defaults` が値を入れる。

```hcl
variables {
  env = "dev"
}

mock_provider "random" {
  mock_resource "random_pet" {
    defaults = {
      id = "mocked-pet"
    }
  }
}

run "pet_comes_from_the_mock" {
  assert {
    condition     = output.pet == "mocked-pet"
    error_message = "the mock was not used"
  }
}
```

```console
$ terraform test -filter=tests/mock.tftest.hcl -no-color
tests/mock.tftest.hcl... in progress
  run "pet_comes_from_the_mock"... pass
tests/mock.tftest.hcl... tearing down
tests/mock.tftest.hcl... pass

Success! 1 passed, 0 failed.
```

`apply` の `run` でも、`id` が、モックの値になった。

プロバイダー全体ではなく、特定のリソースだけを差し替えるときは、`override_resource` を使う。`target` に、リソースのアドレスを書き、`values` に、固定したい値を書く。

```hcl
variables {
  env = "dev"
}

override_resource {
  target = random_pet.pet
  values = {
    id = "fixed-pet"
  }
}

run "pet_is_fixed" {
  assert {
    condition     = output.pet == "fixed-pet"
    error_message = "not fixed"
  }
}
```

```console
$ terraform test -filter=tests/override.tftest.hcl -no-color
tests/override.tftest.hcl... in progress
  run "pet_is_fixed"... pass
tests/override.tftest.hcl... tearing down
tests/override.tftest.hcl... pass

Success! 1 passed, 0 failed.
```

`override_data` と `override_module` も、データソースと、モジュールを、差し替える。`override_data` は `values` を、`override_module` は、固定する出力値を `outputs` に書く。

## オプション

`terraform test` の主なオプションは次のとおりである。

| オプション | 働き |
|---|---|
| `-filter=ファイル` | 指定したテストファイルだけを実行する。複数回書ける。パスは設定のルートからの相対で書く。一致するファイルがなくても、警告が出るだけで成功になる |
| `-verbose` | `run` ごとに、計画または状態を表示する |
| `-json` | 経過を、行ごとの JSON で出す |
| `-junit-xml=パス` | JUnit XML 形式のレポートを、ファイルに保存する |
| `-test-directory=パス` | `tests` のかわりに、テストファイルを探すディレクトリを指す（相対パスだけ）。ルートのディレクトリも、いつも探される |
| `-var`、`-var-file` | 変数の値を渡す |
| `-parallelism=n` | 一つの `run` の中で、同時に実行する操作の数 |

```console
$ terraform test -filter=tests/main.tftest.hcl -junit-xml=report.xml -no-color > /dev/null
$ cat report.xml
<?xml version="1.0" encoding="UTF-8"?><testsuites>
  <testsuite name="tests/main.tftest.hcl" tests="3" skipped="0" failures="0" errors="0">
    <testcase name="name_is_built_from_env" classname="tests/main.tftest.hcl" time="0.091418138" timestamp="2026-12-09T22:01:40Z"></testcase>
    <testcase name="app_input_is_the_name" classname="tests/main.tftest.hcl" time="0.088098535" timestamp="2026-12-09T22:01:40Z"></testcase>
    <testcase name="empty_env_is_rejected" classname="tests/main.tftest.hcl" time="0.056112298" timestamp="2026-12-09T22:01:40Z"></testcase>
  </testsuite>
</testsuites>
```

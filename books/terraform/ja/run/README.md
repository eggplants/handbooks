# 計画と反映の指定

`terraform plan` と `terraform apply` のオプションの一覧は[「`terraform plan`: 変更の計画を見る」](../basics/plan.md)にある。一覧を読んだだけでは使い分けが分かりにくいものを、実際に動かして確かめる。対象は計画の範囲を絞る `-target`、実物を読む範囲を変えるリフレッシュのオプション、同時に操作する数を決める `-parallelism`、質問を止める `-input=false` である。

実演には二つのファイルを使う。`local_file` は、手でファイルを消すだけで、「Terraform の外から変えられたリソース」になる。

```console
$ mkdir run-demo
$ cd run-demo
```

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

resource "local_file" "a" {
  filename = "a.txt"
  content  = "a\n"
}

resource "local_file" "b" {
  filename = "b.txt"
  content  = "b\n"
}
```

この設定を `terraform init` と `terraform apply` で反映したところから、二つのずれを作る。設定の側では `b.txt` の内容を変える。

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

resource "local_file" "a" {
  filename = "a.txt"
  content  = "a\n"
}

resource "local_file" "b" {
  filename = "b.txt"
  content  = "b2\n"
}
```

実物の側では `a.txt` を、Terraform の外で削除する。

```console
$ rm a.txt
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # local_file.a will be created
  # local_file.b must be replaced
Plan: 2 to add, 0 to change, 1 to destroy.
```

`local_file.a` の作成と、`local_file.b` の作り直しが、計画に入った。

## `-target`: 対象を絞る

`-target=アドレス` を付けると、指定したリソースと、それが依存するものだけを、計画の対象にする（`-destroy` の計画では、指定したリソースに依存するものが入る）。`b` だけを指定する。

```console
$ terraform plan -target=local_file.b -no-color | grep -E '^  # |^Plan:'
  # local_file.b must be replaced
Plan: 1 to add, 0 to change, 1 to destroy.
```

`a` の作成が計画から外れた。このとき、警告が出る。

```console
$ terraform plan -target=local_file.b -no-color | sed -n '/^Warning/,/^specifically suggests/p'
Warning: Resource targeting is in effect

You are creating a plan with the -target option, which means that the result of
this plan may not represent all of the changes requested by the current
configuration.

The -target option is not for routine use, and is provided only for exceptional
situations such as recovering from errors or mistakes, or when Terraform
specifically suggests to use it as part of an error message.
```

警告のとおり、`-target` は、通常の運用に使うものではない。エラーからの復旧のような、例外の場面のためにある。`-target` を付けた計画は、設定の全体を反映していないので、そのまま `apply` すると、計画から外れた変更は、残ったままになる。

## 外部の変更を確かめるか、確かめないか

`plan` は、計画を立てる前に、実物の現在の状態を、プロバイダーを通して読む。この読み取りが**リフレッシュ**である。リフレッシュで、Terraform の外から変えられたものが見つかる。

オプションを変えて、同じ状態の計画を比べる。出力から、リフレッシュされたリソース（`Refreshing state...`）と、計画に入った変更（`# ...`）だけを取り出す。

何も指定しないと、すべてのリソースをリフレッシュする。

```console
$ terraform plan -no-color | grep -E 'Refreshing state|^  # |^Plan:'
local_file.b: Refreshing state... [id=89e6c98d92887913cadf06b2adb97f26cde4849b]
local_file.a: Refreshing state... [id=3f786850e387550fdab836ed7e6dc881de23001b]
  # local_file.a will be created
  # local_file.b must be replaced
Plan: 2 to add, 0 to change, 1 to destroy.
```

`-refresh=false` は、リフレッシュを省く。状態に記録された値を、実物の値として使うので、`a.txt` が消えたことに気づかない。

```console
$ terraform plan -refresh=false -no-color | grep -E 'Refreshing state|^  # |^Plan:'
  # local_file.b must be replaced
Plan: 1 to add, 0 to change, 1 to destroy.
```

`-minimal-refresh` は、記録されている状態のまま先に計画を立て、変更が入ったリソースだけをリフレッシュして、計画を立て直す。削除するリソースはリフレッシュされない。この例で変更が入るのは、設定を変えた `b` だけなので、`b` だけがリフレッシュされた。`a` は、リフレッシュされないので、消えたことに気づかない。

```console
$ terraform plan -minimal-refresh -no-color | grep -E 'Refreshing state|^  # |^Plan:'
local_file.b: Refreshing state... [id=89e6c98d92887913cadf06b2adb97f26cde4849b]
  # local_file.b must be replaced
Plan: 1 to add, 0 to change, 1 to destroy.
```

`-refresh-only` は、計画の種類が違う。リフレッシュで見つかった外部の変更を、状態に取り込むだけの計画で、設定に合わせる作業は計画に入らない。

```console
$ terraform plan -refresh-only -no-color | grep -E 'Refreshing state|^  # |^Plan:|Objects have changed'
local_file.a: Refreshing state... [id=3f786850e387550fdab836ed7e6dc881de23001b]
local_file.b: Refreshing state... [id=89e6c98d92887913cadf06b2adb97f26cde4849b]
Note: Objects have changed outside of Terraform
  # local_file.a has been deleted
```

| オプション | リフレッシュする範囲 | 外部の変更に気づくか |
|---|---|---|
| 指定なし | すべて | 気づく |
| `-refresh=false` | なし | 気づかない |
| `-minimal-refresh` | 最初の計画で変更が入るものだけ（削除するものは除く） | 変更が入るものだけ気づく |
| `-refresh-only` | すべて | 気づく（状態にだけ取り込む） |

リフレッシュは実物の API を呼ぶので、リソースが多いと時間がかかる。リフレッシュを省くと計画が速くなるが、古い記録を元に、計画を立てることになる。

## `-parallelism`: 同時に操作する数

Terraform は、依存の関係がないリソースを、同時に操作する。同時に操作する数の上限は、既定で 10 である。`-parallelism=n` で、この上限を変える。

三つの待機リソースを使う（`terraform init` は済ませてある）。依存の関係がないので、同時に作ると、一つ分の時間で終わる。

```console
$ mkdir ../run-parallel
$ cd ../run-parallel
```

```hcl
terraform {
  required_providers {
    time = {
      source  = "hashicorp/time"
      version = "~> 0.14"
    }
  }
}

resource "time_sleep" "s1" {
  create_duration = "3s"
}

resource "time_sleep" "s2" {
  create_duration = "3s"
}

resource "time_sleep" "s3" {
  create_duration = "3s"
}
```

```console
$ SECONDS=0; terraform apply -auto-approve -no-color > /dev/null; echo "${SECONDS} 秒"
3 秒
```

`terraform destroy -auto-approve` で作ったものを削除してから、`-parallelism=1` で、一つずつ作る。

```console
$ SECONDS=0; terraform apply -auto-approve -parallelism=1 -no-color > /dev/null; echo "${SECONDS} 秒"
10 秒
```

上限を下げると、同時に呼ぶ API の数が減る。プロバイダーの API に、同時に受け付ける数の制限があるときに使う。

## `-input=false`: 質問しない

値が決まっていない変数があると、Terraform は、端末から値を聞く。答える人がいない CI では、聞かずに、エラーで終わるほうが分かりやすい。`-input=false` を付けると、質問を出さずに、エラーで終わる。止まるのは変数の値などの質問で、`apply` の承認の質問は止まらない。承認を省くには、`-auto-approve` か保存した計画を使う。

```console
$ mkdir ../run-input
$ cd ../run-input
```

```hcl
variable "name" {
  type = string
}

output "greeting" {
  value = "hello, ${var.name}"
}
```

```console
$ terraform plan -input=false -no-color

Error: No value for required variable

  on main.tf line 1:
   1: variable "name" {

The root module input variable "name" is not set, and has no default value. Use
a -var or -var-file command line argument to provide a value for this variable.
```

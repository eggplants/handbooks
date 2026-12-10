# `terraform plan`: 変更の計画を見る

`terraform plan` は、設定ファイルと状態ファイルと実際のものを突き合わせて、「`apply` すると何が起きるか」を計画として表示するコマンドである。表示するだけで、何も変えない。そのため、何度実行しても安全で、`apply` の前に必ず目を通すものになる。

## 最初の計画

`hello` ディレクトリに、`random_pet` と `local_file` に加えて、`terraform_data` を一つ置く。`terraform_data` は、何も作らずに、渡した値を状態に持つだけの組み込みのリソースで、あとで「その場で更新できる変更」を見せるために使う。

```console
$ mkdir hello
$ cd hello
```

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

resource "random_pet" "name" {
  length = 2
}

resource "local_file" "greeting" {
  filename = "${path.module}/greeting.txt"
  content  = "Hello, ${random_pet.name.id}!\n"
}

resource "terraform_data" "note" {
  input = "v1"
}
```

`terraform init` で初期化してから、計画を見る。

```console
$ terraform plan

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # local_file.greeting will be created
  + resource "local_file" "greeting" {
      + content              = (known after apply)
      + content_base64sha256 = (known after apply)
      + content_base64sha512 = (known after apply)
      + content_md5          = (known after apply)
      + content_sha1         = (known after apply)
      + content_sha256       = (known after apply)
      + content_sha512       = (known after apply)
      + directory_permission = "0777"
      + file_permission      = "0777"
      + filename             = "./greeting.txt"
      + id                   = (known after apply)
    }

  # random_pet.name will be created
  + resource "random_pet" "name" {
      + id        = (known after apply)
      + length    = 2
      + separator = "-"
    }

  # terraform_data.note will be created
  + resource "terraform_data" "note" {
      + id     = (known after apply)
      + input  = "v1"
      + output = (known after apply)
    }

Plan: 3 to add, 0 to change, 0 to destroy.

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

計画は次の順に読む。

- 冒頭の `+ create` はこの計画に出てくる操作の記号の一覧である。
- `# local_file.greeting will be created` は、リソースのアドレスと、何が起きるかを一行で言う。計画の中では、まずこの行だけを拾って読めば全体がつかめる。
- `+ resource "local_file" "greeting" {` 以下は、そのリソースが持つ属性の一覧である。行頭の `+` は新しく設定される属性であることを示す。
- `(known after apply)` は、実際に作ってみないと決まらない値である。`random_pet` の名前を参照している `content` も、名前が決まるまで値が決まらない。
- 最後の `Plan: 3 to add, 0 to change, 0 to destroy.` は、作る操作、更新する操作、削除する操作の数である。

計画の末尾の `Note: You didn't use the -out option` は、この計画を保存していないので、あとで `terraform apply` を実行すると、その時点の状態で計画を立て直すことを知らせている。計画を保存して、その内容のとおりに反映する方法は、[「`-out`: 計画を保存して反映する」](../run/plan-file.md)で扱う。

## 変更の種類

一度反映してから、設定を変えて、計画がどう変わるかを見る。反映のコマンドは次のページで扱うので、ここでは結果だけを使う。

`terraform_data` の値と、ファイルに書く文章を変える。

```diff
 resource "local_file" "greeting" {
   filename = "${path.module}/greeting.txt"
-  content  = "Hello, ${random_pet.name.id}!\n"
+  content  = "Hi, ${random_pet.name.id}!\n"
 }

 resource "terraform_data" "note" {
-  input = "v1"
+  input = "v2"
 }
```

```console
$ terraform plan
terraform_data.note: Refreshing state... [id=f7638959-0138-5916-d1dd-5b55eec0f89b]
random_pet.name: Refreshing state... [id=credible-chipmunk]
local_file.greeting: Refreshing state... [id=8caf59a2abb48003ab966d2fe506e45173cb31ec]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  ~ update in-place
-/+ destroy and then create replacement

Terraform will perform the following actions:

  # local_file.greeting must be replaced
-/+ resource "local_file" "greeting" {
      ~ content              = <<-EOT # forces replacement
          - Hello, credible-chipmunk!
          + Hi, credible-chipmunk!
        EOT
      ~ content_base64sha256 = "fnsw96EvxMIAWnOjWr5sciKzb/TBAWbT5xPOhIOo/m0=" -> (known after apply)
      ~ content_base64sha512 = "aW06vTFDCPou6eucTCOyytTbzD5vwhdlC55RfFnEHn8lLm215fH6r/W07CiahXbMouQMylK0UuLhuJOMhyKV/Q==" -> (known after apply)
      ~ content_md5          = "289a96e5011390a7644acf2cfff8a48d" -> (known after apply)
      ~ content_sha1         = "8caf59a2abb48003ab966d2fe506e45173cb31ec" -> (known after apply)
      ~ content_sha256       = "7e7b30f7a12fc4c2005a73a35abe6c7222b36ff4c10166d3e713ce8483a8fe6d" -> (known after apply)
      ~ content_sha512       = "696d3abd314308fa2ee9eb9c4c23b2cad4dbcc3e6fc217650b9e517c59c41e7f252e6db5e5f1faaff5b4ec289a8576cca2e40cca52b452e2e1b8938c872295fd" -> (known after apply)
      ~ id                   = "8caf59a2abb48003ab966d2fe506e45173cb31ec" -> (known after apply)
        # (3 unchanged attributes hidden)
    }

  # terraform_data.note will be updated in-place
  ~ resource "terraform_data" "note" {
        id     = "f7638959-0138-5916-d1dd-5b55eec0f89b"
      ~ input  = "v1" -> "v2"
      ~ output = "v1" -> (known after apply)
    }

Plan: 1 to add, 1 to change, 1 to destroy.

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

計画には、操作の種類が二つ出る。

- `~`（update in-place）: 既存のものを、その場で更新する。`terraform_data.note` の `input` が `"v1" -> "v2"` に変わる。`->` の左が今の値、右が変更後の値である。
- `-/+`（replace）: 既存のものを削除して、作り直す。`local_file.greeting` の `content` を変えたので、ファイルを作り直す計画になっている。`# forces replacement` が付いた属性が作り直しの原因である。プロバイダーは属性ごとに、変えたときにその場で更新できるか、作り直しが要るかを決めている。最後の `Plan: 1 to add, 1 to change, 1 to destroy.` では、作り直しが、作る操作と削除する操作の両方に数えられている。

作り直しは、更新よりも影響が大きい。計画に `-/+` や `-` が出たら、実行の前に、何が消え、何が作り直されるのかを必ず確かめる。

計画に出る主な記号は次のとおりである。

| 記号 | 意味 |
|---|---|
| `+` | 作る（create） |
| `-` | 削除する（destroy） |
| `~` | その場で更新する（update in-place） |
| `-/+` | 削除してから、作り直す（destroy and then create replacement） |
| `+/-` | 先に作ってから、古いものを削除する（`create_before_destroy`） |
| `<=` | データソースを読む（read） |

## 終了コードで違いを知る

`-detailed-exitcode` を付けると、変更があるかどうかが終了コードに出る。CI で、「計画に差があるか」を判定するときに使う。差の中身まで調べて止めたいときは、`-json` と `jq` を使う（[「`jq` で計画を検査して CI で止める」](../recipes/plan-guard.md)）。

| 終了コード | 意味 |
|---|---|
| 0 | 成功し、差がない |
| 1 | エラー |
| 2 | 成功し、差がある |

```console
$ terraform plan -detailed-exitcode > /dev/null; echo $?
2
```

差を反映したあとで実行すると、終了コードは 0 になる。

```console
$ terraform plan -detailed-exitcode; echo $?
terraform_data.note: Refreshing state... [id=f7638959-0138-5916-d1dd-5b55eec0f89b]
random_pet.name: Refreshing state... [id=credible-chipmunk]
local_file.greeting: Refreshing state... [id=cf848e481a74646a4c127e21eefe0fe03493fa81]

No changes. Your infrastructure matches the configuration.

Terraform has compared your real infrastructure against your configuration and
found no differences, so no changes are needed.
0
```

存在しない変数ファイルを指定すると、エラーで終了コード 1 になる。

```console
$ terraform plan -detailed-exitcode -var-file=missing.tfvars > /dev/null 2>&1; echo $?
1
```

## 外で変わったものを見る

状態ファイルは、前回の `apply` の時点の記録である。一方で、`terraform` を介さずに、誰かが実物を変えたり消したりすることがある。`plan` は、計画を立てる前に、実物を調べて、状態の記録を実物に合わせる（リフレッシュ）。この更新はメモリの上だけで行われ、状態ファイルは書き換わらない。作ったファイルを、`terraform` の外で消してみる。

```console
$ rm greeting.txt
$ terraform plan
terraform_data.note: Refreshing state... [id=f7638959-0138-5916-d1dd-5b55eec0f89b]
random_pet.name: Refreshing state... [id=credible-chipmunk]
local_file.greeting: Refreshing state... [id=cf848e481a74646a4c127e21eefe0fe03493fa81]

Terraform used the selected providers to generate the following execution plan.
Resource actions are indicated with the following symbols:
  + create

Terraform will perform the following actions:

  # local_file.greeting will be created
  + resource "local_file" "greeting" {
      + content              = <<-EOT
            Hi, credible-chipmunk!
        EOT
      + content_base64sha256 = (known after apply)
      + content_base64sha512 = (known after apply)
      + content_md5          = (known after apply)
      + content_sha1         = (known after apply)
      + content_sha256       = (known after apply)
      + content_sha512       = (known after apply)
      + directory_permission = "0777"
      + file_permission      = "0777"
      + filename             = "./greeting.txt"
      + id                   = (known after apply)
    }

Plan: 1 to add, 0 to change, 0 to destroy.

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

計画は `local_file.greeting` を作る（`+ create`）と言っている。一方で、「ファイルが外で消された」という説明は出てこない。通常の計画は外で起きた変化のうち、計画で変わるリソースや出力が参照している属性の変化だけを、「Objects have changed outside of Terraform」に載せる。この例では、`local_file.greeting` の属性を参照する式がどこにもない。別のリソースが `local_file.greeting.content_md5` を参照していて、その変化で更新される計画になれば、その属性の変化は報告される。

外で変わったものを、すべて確かめるには、`-refresh-only` を付ける。

```console
$ terraform plan -refresh-only
terraform_data.note: Refreshing state... [id=f7638959-0138-5916-d1dd-5b55eec0f89b]
random_pet.name: Refreshing state... [id=credible-chipmunk]
local_file.greeting: Refreshing state... [id=cf848e481a74646a4c127e21eefe0fe03493fa81]

Note: Objects have changed outside of Terraform

Terraform detected the following changes made outside of Terraform since the
last "terraform apply" which may have affected this plan:

  # local_file.greeting has been deleted
  - resource "local_file" "greeting" {
      - content              = <<-EOT
            Hi, credible-chipmunk!
        EOT -> null
      - content_base64sha256 = "TBSvVHIWVho/OnC1OHYi0t1br+t5Y0z/f4WP/Pkj17o=" -> null
      - content_base64sha512 = "5+Q4eZOSOm1SeqrLex5p4DgoAA0ukpRyr7uywsMP9KtzOWiIkPr7O80wigz1jvPcgSZOhV8CmAQUxO8x+8qspw==" -> null
      - content_md5          = "e5ca23e7cdf58c8c12b2f45f87766a90" -> null
      - content_sha1         = "cf848e481a74646a4c127e21eefe0fe03493fa81" -> null
      - content_sha256       = "4c14af547216561a3f3a70b5387622d2dd5bafeb79634cff7f858ffcf923d7ba" -> null
      - content_sha512       = "e7e4387993923a6d527aaacb7b1e69e03828000d2e929472afbbb2c2c30ff4ab7339688890fafb3bcd308a0cf58ef3dc81264e855f02980414c4ef31fbcaaca7" -> null
      - directory_permission = "0777" -> null
      - file_permission      = "0777" -> null
      - filename             = "./greeting.txt" -> null
      - id                   = "cf848e481a74646a4c127e21eefe0fe03493fa81" -> null
    }


This is a refresh-only plan, so Terraform will not take any actions to undo
these. If you were expecting these changes then you can apply this plan to
record the updated values in the Terraform state without changing any remote
objects.

───────────────────────────────────────────────────────────────────────────────

Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
```

`# local_file.greeting has been deleted` は、実物がなくなっていたことを示す。「This is a refresh-only plan」は、この計画が状態ファイルの記録だけを実物に合わせるものであり、実物を元に戻す操作は含まないことを示す。記録を合わせるには、`terraform apply -refresh-only` を実行する。

## 主なオプション

この表のオプションの多くは、`terraform apply` と `terraform destroy` でも使える。`-out`、`-detailed-exitcode`、`-generate-config-out` は `plan` だけのオプションで、`destroy` は、さらに `-destroy`、`-refresh-only`、`-replace` も受け付けない。

| オプション | 働き |
|---|---|
| `-out=PATH` | 計画をファイルに保存する |
| `-var 'NAME=VALUE'`、`-var-file=FILE` | 入力変数に値を渡す（[「変数の値の渡し方と優先順位」](../values/passing.md)） |
| `-destroy` | 管理しているものをすべて削除する計画にする |
| `-refresh-only` | 実物に合わせて状態の記録だけを更新する計画にする |
| `-refresh=false` | 計画の前のリフレッシュを飛ばす。速くなるが、古い記録に基づく計画になりうる |
| `-minimal-refresh` | 最初の計画で変わっていなかったものは、リフレッシュを飛ばす |
| `-replace=ADDRESS` | 指定したリソースを作り直す計画にする（[「`-replace`: 作り直す」](../refactor/replace.md)） |
| `-target=ADDRESS` | 指定したリソースと、それが依存するものだけを対象にする（`destroy` では、指定したリソースと、それに依存するものが対象になる）。例外的な場面のための機能である |
| `-detailed-exitcode` | 終了コードで、差の有無を知らせる |
| `-lock=false`、`-lock-timeout=DURATION` | 状態のロックを取らない、または取れるまで、指定した時間を上限に待つ（[「ロックと `terraform force-unlock`」](../state/locking.md)） |
| `-parallelism=N` | 同時に実行する操作の数。既定は 10 |
| `-input=false` | 変数の値などの入力を求めない。`apply` と `destroy` の承認の質問は残る |
| `-compact-warnings` | エラーがないときの警告を、要約だけで表示する |
| `-no-color` | 色を付けない |
| `-generate-config-out=PATH` | `import` ブロックのリソースについて、設定を生成する（実験的） |

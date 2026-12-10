# `data`: 既存の情報を読む

データソースはすでにあるものの情報を、設定の中に取り込む。リソースと違って、作ったり変えたりしない。ファイルの中身、別の設定が公開した値、HTTP で取れる情報など、Terraform の外で決まっている値を、設定の中で使いたいときに使う。

## データソースを書く

`data "<種類>" "<名前>"` と書く。参照するときは、`data.<種類>.<名前>.<属性>` と、先頭に `data.` を付ける。`local_file` データソースで、Terraform の外で用意したファイルを読んでみる。

```console
$ mkdir motd
$ cd motd
$ echo "Welcome" > motd.txt
```

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

data "local_file" "motd" {
  filename = "${path.module}/motd.txt"
}

output "motd" {
  value = data.local_file.motd.content
}
```

```console
$ terraform apply -auto-approve
data.local_file.motd: Reading...
data.local_file.motd: Read complete after 0s [id=15475108dae528b14d0c4a4493cb19b8b3bf042d]

Changes to Outputs:
  + motd = <<-EOT
        Welcome
    EOT

You can apply this plan to save these new output values to the Terraform state,
without changing any real infrastructure.

Apply complete! Resources: 0 added, 0 changed, 0 destroyed.

Outputs:

motd = <<EOT
Welcome

EOT
```

`data.local_file.motd: Reading...` が、データソースの読み取りである。`apply` の最後の `Outputs:` に、ファイルの中身が出ている。ファイルを書き換えたあとで `terraform apply` を実行すれば、読み取りが再び行われて、新しい中身が使われる。データソースは `plan` のたびに読み直される。

## 読み取りの時期

データソースは、引数がすべて計画の時点で分かっていれば、`plan` の時点で読み取る。引数に、作ったあとに決まる値が含まれているときや、依存先のリソースに保留中の変更があるときは、読み取りを `apply` まで遅らせる。計画では `<=` の記号と、`will be read during apply` で示される。

```console
$ cd ..
$ mkdir defer
$ cd defer
```

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

resource "local_file" "src" {
  filename = "${path.module}/src.txt"
  content  = "v1\n"
}

data "local_file" "copy" {
  filename   = "${path.module}/src.txt"
  depends_on = [local_file.src]
}

output "copy" {
  value = data.local_file.copy.content
}
```

```console
$ terraform plan -no-color | grep -E '^  # |^ <= |Plan:|\(depends|\+ copy'
 <= read (data resources)
  # data.local_file.copy will be read during apply
  # (depends on a resource or a module with changes pending)
 <= data "local_file" "copy" {
  # local_file.src will be created
Plan: 1 to add, 0 to change, 0 to destroy.
  + copy = (known after apply)
```

`data.local_file.copy` は、`src.txt` を読む。`src.txt` は `local_file.src` が作るので、まだ存在しない。`depends_on` で、`local_file.src` の変更が保留中だと分かっているから、読み取りを `apply` まで遅らせている。遅らせると、このデータソースの値を使う式の結果も、計画の時点では決まらない。`output` が `(known after apply)` になるのは、そのためである。

`depends_on` の依存先に、保留中の変更がなければ、データソースは `plan` の時点で読み取る。ただし、不要な `depends_on` を書くと、依存先に変更が出たときに、データソースの読み取りが遅れて、計画の見通しが悪くなる。

## `external`: プログラムの結果を取り込む

`external` プロバイダーのデータソースは外部のプログラムを実行して、その結果を取り込む。プログラムは標準入力で JSON のオブジェクトを受け取り、標準出力に、値がすべて文字列の JSON オブジェクトを書く。ここでは、`jq` を使うシェルスクリプトで、あいさつを組み立てる。

```console
$ cd ..
$ mkdir ext
$ cd ext
```

```sh
NAME=$(jq -r .name)
jq -n --arg msg "Hello, $NAME" '{message: $msg}'
```

```hcl
terraform {
  required_providers {
    external = {
      source  = "hashicorp/external"
      version = "~> 2.4"
    }
  }
}

data "external" "greet" {
  program = ["sh", "${path.module}/greet.sh"]

  query = {
    name = "Terraform"
  }
}

output "message" {
  value = data.external.greet.result.message
}
```

```console
$ terraform apply -auto-approve | grep -A3 Outputs
Changes to Outputs:
  + message = "Hello, Terraform"

You can apply this plan to save these new output values to the Terraform
--
Outputs:

message = "Hello, Terraform"
```

`query` の値がプログラムの標準入力に JSON で渡され、プログラムの出力が `result` で取り出せる。プログラムが失敗する（終了コードが 0 以外）と、エラーになる。

データソースは `plan` のたびに実行される。外部のプログラムは、何度実行しても結果が変わらず、副作用がなく、短い時間で終わるものでなければならない。副作用のある処理を書く場所ではない。

## `http`: HTTP で取得する

`http` プロバイダーのデータソースは URL に GET リクエストを送る。レスポンスの本体は `response_body` に、ステータスコードは `status_code` に入る。手元の HTTP サーバーに、JSON を返させてみる。`www` ディレクトリに `status.json` を置き、別の端末で、そのディレクトリを配信するサーバーを起動しておく。

```console
$ cd ..
$ mkdir www
$ echo '{"state":"ok"}' > www/status.json
$ python3 -m http.server 8000 --bind 127.0.0.1 --directory www
```

`terraform` を実行するディレクトリは、別に作る。

```console
$ mkdir web
$ cd web
```

```hcl
terraform {
  required_providers {
    http = {
      source  = "hashicorp/http"
      version = "~> 3.6"
    }
  }
}

data "http" "status" {
  url = "http://127.0.0.1:8000/status.json"
}

output "code" {
  value = data.http.status.status_code
}

output "state" {
  value = jsondecode(data.http.status.response_body).state
}
```

```console
$ terraform apply -auto-approve | grep -A4 Outputs
Changes to Outputs:
  + code  = 200
  + state = "ok"

You can apply this plan to save these new output values to the Terraform
--
Outputs:

code = 200
state = "ok"
```

`response_body` が JSON のときは、`jsondecode()` で、オブジェクトに変換して使える。

## `terraform_remote_state`: 別の設定の出力を読む

`terraform_remote_state` データソースは、別の Terraform の設定が状態ファイルに記録した出力値を読む。設定を、役割ごとに別の作業ディレクトリに分けて、前の設定の結果を、次の設定が使うときに便利である。

```console
$ cd ..
$ mkdir producer
$ cd producer
```

```hcl
output "greeting" {
  value = "hello from producer"
}
```

```console
$ terraform apply -auto-approve | grep -A2 Outputs
Changes to Outputs:
  + greeting = "hello from producer"

--
Outputs:

greeting = "hello from producer"
```

読む側は `backend` の種類と、状態ファイルの場所を指定する。ここでは、ローカルのファイルを読む。

```console
$ cd ..
$ mkdir consumer
$ cd consumer
```

```hcl
data "terraform_remote_state" "producer" {
  backend = "local"

  config = {
    path = "../producer/terraform.tfstate"
  }
}

output "from_producer" {
  value = data.terraform_remote_state.producer.outputs.greeting
}
```

```console
$ terraform apply -auto-approve | grep -A2 Outputs
Changes to Outputs:
  + from_producer = "hello from producer"

--
Outputs:

from_producer = "hello from producer"
```

読めるのは、出力値（`output`）だけである。`terraform_remote_state` を使うと、読む側に、状態ファイルへのアクセス権が要る。状態ファイルには出力値以外の機密情報も入りうるので、アクセスできる範囲が広がることに注意する。必要な値だけを渡すなら、そのリソースの属性を、公開された手段（パラメーターストアなど）に書き出して、`data` で読む方法もある。

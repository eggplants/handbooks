# 参照と依存関係

リソースを、どの順番で作り、どの順番で消すか。Terraform は設定に書いた参照から、リソースの依存関係を組み立てて、その順番を決める。順番を設定に書く必要はない。

![random_pet を参照している local_file が、random_pet の完了を待ってから作られる。互いに参照していないリソースは、同時に作られる](../images/dependency-graph.svg)

## 参照が依存関係になる

あるリソースの引数に、別のリソースの属性を書くと、参照した側が、参照された側に依存する。依存される側が先に作られ、依存する側があとに作られる。削除はその逆の順になる。

```console
$ mkdir graph
$ cd graph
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
```

`terraform graph` は、依存関係を表示する。出力は Graphviz の DOT 言語である。

```console
$ terraform graph
digraph G {
  rankdir = "RL";
  node [shape = rect, fontname = "sans-serif"];
  "local_file.greeting" [label="local_file.greeting"];
  "random_pet.name" [label="random_pet.name"];
  "local_file.greeting" -> "random_pet.name";
}
```

矢印は「依存する」の向きに引いてある。`"local_file.greeting" -> "random_pet.name"` は、`local_file.greeting` が `random_pet.name` に依存するという意味である。`-format=mermaid` を付けると、Mermaid の書式で出力する。Markdown に埋め込める。

```console
$ terraform graph -format=mermaid
flowchart LR
  local_file.greeting["local_file.greeting"]
  random_pet.name["random_pet.name"]
  local_file.greeting --> random_pet.name
```

## 同時に実行する

依存関係のないリソースは、同時に実行する。同時に動かす数は `-parallelism` で決まり、既定は 10 である。`time_sleep` は、指定した時間だけ待つリソースである。2 秒待つリソースを二つ作ってみる。

```hcl
terraform {
  required_providers {
    time = {
      source  = "hashicorp/time"
      version = "~> 0.14"
    }
  }
}

resource "time_sleep" "a" {
  create_duration = "2s"
}

resource "time_sleep" "b" {
  create_duration = "2s"
}
```

```console
$ SECONDS=0; terraform apply -auto-approve | grep complete; echo "${SECONDS} 秒"
time_sleep.b: Creation complete after 2s [id=2026-12-09T21:12:42Z]
time_sleep.a: Creation complete after 2s [id=2026-12-09T21:12:42Z]
Apply complete! Resources: 2 added, 0 changed, 0 destroyed.
2 秒
```

二つとも 2 秒で終わり、全体でも 2 秒ほどで済んだ。順番に作っていれば 4 秒かかる。`-parallelism=1` を付けると、同時に実行する数が 1 になり、順番に作る。先に `terraform destroy -auto-approve` で作ったものを消してから、もう一度反映する。

```console
$ SECONDS=0; terraform apply -auto-approve -parallelism=1 | grep complete; echo "${SECONDS} 秒"
time_sleep.a: Creation complete after 2s [id=2026-12-09T21:12:45Z]
time_sleep.b: Creation complete after 2s [id=2026-12-09T21:12:47Z]
Apply complete! Resources: 2 added, 0 changed, 0 destroyed.
4 秒
```

## `depends_on`: 参照に表れない依存関係を書く

リソースが別のリソースの属性を使っていなくても、そのリソースの完了を待ってから作りたいことがある。たとえば、設定の反映に時間がかかるリソースの完了を待って、次のリソースを作る場合である。このときは、`depends_on` に、依存先のリソースのアドレスを並べる。

```hcl
terraform {
  required_providers {
    time = {
      source  = "hashicorp/time"
      version = "~> 0.14"
    }
  }
}

resource "time_sleep" "wait" {
  create_duration = "2s"
}

resource "terraform_data" "after" {
  input = "ready"

  depends_on = [time_sleep.wait]
}
```

```console
$ terraform apply -auto-approve | grep -E 'Creating|Creation complete'
time_sleep.wait: Creating...
time_sleep.wait: Creation complete after 2s [id=2026-12-09T21:12:50Z]
terraform_data.after: Creating...
terraform_data.after: Creation complete after 0s [id=b9692741-a249-d39c-7507-f9311350fd85]
```

`time_sleep.wait` の作成が終わってから、`terraform_data.after` の作成が始まる。`terraform_data.after` は、`time_sleep.wait` の属性を使っていないので、`depends_on` を書かなければ、二つは同時に作られる。

`depends_on` は、参照では表せない場合の手段である。参照で順番が決まるなら、`depends_on` は要らない。必要のない `depends_on` は設定の意図を読みにくくする。データソースの読み取りを、`apply` の時点まで遅らせることもある（[「`data`: 既存の情報を読む」](data.md)）。

## 依存の向きが循環するとき

`a` が `b` に依存し、`b` が `a` に依存すると、どちらを先に作ればよいか決まらない。Terraform はこれをエラーにする。

```hcl
resource "terraform_data" "a" {
  input = terraform_data.b.output
}

resource "terraform_data" "b" {
  input = terraform_data.a.output
}
```

```console
$ terraform validate
╷
│ Error: Cycle:
│   terraform_data.a
│   terraform_data.b
│
│
╵
```

循環に含まれるリソースの一覧が出る。参照を見直して、循環を断ち切る。どの参照が循環を作っているか分かりにくいときは、`terraform graph -type=plan -draw-cycles` を使う。循環している辺が赤い線の指定つきで出力される。

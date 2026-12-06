# `cdktn destroy`: 作ったものを片づける

試しに作ったリソースは使い終わったら `cdktn destroy` で消す。`tofu destroy` と同じ働きで、スタックが管理しているリソースをすべて削除する。承認の流れは `cdktn deploy` と同じで、端末では `Approve` を選ぶと始まる。ここでは `--auto-approve` を付けて、承認を省く。

```console
$ cdktn destroy --auto-approve
OpenTofu will perform the following actions:
hello    # local_file.greeting (greeting) will be destroyed
  - resource "local_file" "greeting" {
      - content              = <<-EOT
            Hello again, CDK Terrain!
        EOT -> null
      - content_base64sha256 = "PqUOIk8ipb2TZhCYlHKnOuxhxWf8o9wgcd2LxFEN/Ts=" -> null
      - content_base64sha512 = "+jB7s3xFssdY5M/6J61rvYv2hoZwFfdSwenes3WLTQb+aWGfOdvbSqKLZc5al8OD0fdTgN2ECl0dqlZy9HUFZg==" -> null
      - content_md5          = "5f9f4ced80f04c7949e065c069c02145" -> null
      - content_sha1         = "50ae5ba8810330bdae0a61bbf38248369561ee69" -> null
      - content_sha256       = "3ea50e224f22a5bd936610989472a73aec61c567fca3dc2071dd8bc4510dfd3b" -> null
      - content_sha512       = "fa307bb37c45b2c758e4cffa27ad6bbd8bf686867015f752c1e9deb3758b4d06fe69619f39dbdb4aa28b65ce5a97c383d1f75380dd840a5d1daa5672f4750566" -> null
      - directory_permission = "0777" -> null
      - file_permission      = "0777" -> null
      - filename             = "greeting.txt" -> null
      - id                   = "50ae5ba8810330bdae0a61bbf38248369561ee69" -> null
    }
Plan: 0 to add, 0 to change, 1 to destroy.

Changes to Outputs:
  - path = "greeting.txt" -> null
hello  local_file.greeting: Destroying... [id=50ae5ba8810330bdae0a61bbf38248369561ee69]
hello  local_file.greeting: Destruction complete after 0s
hello
Destroy complete! Resources: 1 destroyed.
```

`- destroy` の記号が付いたリソースが、削除の対象である。削除されたことは、スタックのディレクトリを見ても分かる。

```console
$ ls cdktf.out/stacks/hello
cdk.tf.json  plan  settings.tf.json  settings.tofu.json
```

`greeting.txt` は消え、`cdk.tf.json` などの設定ファイルは残っている。`cdktn destroy` が消すのは、スタックが作ったリソースだけだからである。状態のファイル `terraform.hello.tfstate` もプロジェクトのディレクトリに残る。

```console
$ ls -A ~/hello | grep tfstate
terraform.hello.tfstate
terraform.hello.tfstate.backup
```

状態のファイルは、削除したリソースがないことを記録した状態で残っている。プロジェクトを捨てるなら、ディレクトリごと削除する。

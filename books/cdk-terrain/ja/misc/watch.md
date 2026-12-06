# `cdktn watch`: 変更のたびに反映する

`cdktn watch` は、アプリケーションのファイルを保存するたびに、`cdktn deploy` を実行する。コードを少しずつ書き換えながら、リソースへの反映を確かめる作業で使う。コマンドの説明に `[experimental]` と付いている、実験的な機能である。

ここでは、基本の章で使った `~/hello` を、`watch` で動かす。別の端末で `main.ts` の `content` を書き換えたものとして、端末の `cdktn watch` の様子を見る。

```console
$ cd ~/hello
$ cdktn watch --auto-approve
hello    # local_file.greeting (greeting) must be replaced
-/+ resource "local_file" "greeting" {
      ~ content              = <<-EOT # forces replacement
          - Hello again, CDK Terrain!
          + Hello from watch!
        EOT
      ~ content_base64sha256 = "PqUOIk8ipb2TZhCYlHKnOuxhxWf8o9wgcd2LxFEN/Ts=" -> (known after apply)
      ~ content_base64sha512 = "+jB7s3xFssdY5M/6J61rvYv2hoZwFfdSwenes3WLTQb+aWGfOdvbSqKLZc5al8OD0fdTgN2ECl0dqlZy9HUFZg==" -> (known after apply)
      ~ content_md5          = "5f9f4ced80f04c7949e065c069c02145" -> (known after apply)
      ~ content_sha1         = "50ae5ba8810330bdae0a61bbf38248369561ee69" -> (known after apply)
      ~ content_sha256       = "3ea50e224f22a5bd936610989472a73aec61c567fca3dc2071dd8bc4510dfd3b" -> (known after apply)
      ~ content_sha512       = "fa307bb37c45b2c758e4cffa27ad6bbd8bf686867015f752c1e9deb3758b4d06fe69619f39dbdb4aa28b65ce5a97c383d1f75380dd840a5d1daa5672f4750566" -> (known after apply)
      ~ id                   = "50ae5ba8810330bdae0a61bbf38248369561ee69" -> (known after apply)
        # (3 unchanged attributes hidden)
    }
Plan: 1 to add, 0 to change, 1 to destroy.
hello  local_file.greeting: Destroying... [id=50ae5ba8810330bdae0a61bbf38248369561ee69]
hello  local_file.greeting: Destruction complete after 0s
hello  local_file.greeting: Creating...
hello  local_file.greeting: Creation complete after 0s [id=9d92de483d04d4d6ac9297ab64ba499bc31e9005]
hello
Apply complete! Resources: 1 added, 0 changed, 1 destroyed.

Outputs:
path = "greeting.txt"
```

`cdktn watch` は、起動すると一度 `deploy` を実行して、`Waiting for changes...` で待つ。`main.ts` が保存されると、合成から `plan` と `apply` までを、もう一度実行した。上の出力は `content` の変更で、`local_file` が作り直されたところである。`Ctrl+C` で終了する。

`--auto-approve` を付けないと、変更のたびに、承認の選択肢が出る。`--parallelism` と `--terraform-parallelism` は `cdktn deploy` と同じ意味である。

## `watchPattern`: 監視するファイルを決める

`watchPattern` の既定値は、`language` に応じた glob である。

```console
$ jq .watchPattern cdktf.json
[
  "./**/*.ts"
]
```

| `language` | 既定の `watchPattern` |
|---|---|
| `typescript` | `./**/*.ts` |
| `python` | `./**/*.py` |
| `java` | `src/**/*.java` |
| `csharp` | `./**/*.cs` |
| `go` | `./**/*.go` |

**`cdktn watch` は、初めて実行するとき、`cdktf.json` を書き換える。** バージョン管理しているプロジェクトでは、`cdktf.json` に差分が出る。監視したいファイルが違うときは、`watchPattern` を、glob の文字列か、その配列で書き直す。

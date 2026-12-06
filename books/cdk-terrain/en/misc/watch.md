# `cdktn watch`: apply on every change

`cdktn watch` runs `cdktn deploy` every time you save a file of the application. You use it when you change the code bit by bit and check the effect on the resources as you go. It is an experimental feature, marked `[experimental]` in the command's description.

Here we run `~/hello`, the project from the basics chapter, with `watch`. Assume you change `content` in `main.ts` from another terminal, and look at what `cdktn watch` does in its own terminal.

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

When it starts, `cdktn watch` runs `deploy` once and then waits at `Waiting for changes...`. When `main.ts` was saved, it ran everything again, from synthesis through `plan` to `apply`. The output above is for a change to `content`, where `local_file` was recreated. Quit with `Ctrl+C`.

Without `--auto-approve`, the approval choices appear on every change. `--parallelism` and `--terraform-parallelism` mean the same as in `cdktn deploy`.

## `watchPattern`: choose which files to watch

The default `watchPattern` is a glob that depends on `language`.

```console
$ jq .watchPattern cdktf.json
[
  "./**/*.ts"
]
```

| `language` | Default `watchPattern` |
|---|---|
| `typescript` | `./**/*.ts` |
| `python` | `./**/*.py` |
| `java` | `src/**/*.java` |
| `csharp` | `./**/*.cs` |
| `go` | `./**/*.go` |

**The first time you run it, `cdktn watch` rewrites `cdktf.json`.** In a project under version control, `cdktf.json` then shows a diff. If you want to watch different files, rewrite `watchPattern` as a glob string or as an array of them.

# `cdktn destroy`: clean up what you created

When you are done with the resources you created for a trial, remove them with `cdktn destroy`. It works like `tofu destroy` and deletes every resource the stack manages. The approval flow is the same as for `cdktn deploy`, and on a terminal you start by choosing `Approve`. Here we pass `--auto-approve` to skip the approval.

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

The resources marked `- destroy` are the ones to be deleted. You can also see the deletion by looking at the stack's directory.

```console
$ ls cdktf.out/stacks/hello
cdk.tf.json  plan  settings.tf.json  settings.tofu.json
```

`greeting.txt` is gone, and the configuration files such as `cdk.tf.json` remain, because `cdktn destroy` removes only the resources that the stack created. The state file `terraform.hello.tfstate` also remains in the project directory.

```console
$ ls -A ~/hello | grep tfstate
terraform.hello.tfstate
terraform.hello.tfstate.backup
```

The state file remains in a state that records that the deleted resources no longer exist. To discard the project, delete the whole directory.

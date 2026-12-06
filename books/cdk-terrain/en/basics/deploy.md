# `cdktn diff` / `cdktn deploy`: check changes and apply them

Now that `cdktn synth` has produced the configuration, check what Terraform or OpenTofu will do before you apply it.

## `cdktn diff`: read the plan

`cdktn diff` does the same job as `plan`. You can also use `cdktn plan` as an alias. It changes nothing and only shows what would happen if you ran it.

```console
$ cdktn diff

hello  Initializing the backend...
hello
Successfully configured the backend "local"! OpenTofu will automatically
use this backend unless the backend configuration changes.
hello  Initializing provider plugins...
hello  - Finding hashicorp/local versions matching "2.9.1"...
hello  - Installing hashicorp/local v2.9.1 to the shared cache directory...
hello  - Installed hashicorp/local v2.9.1 (signed, key ID 0C0AF313E5FD9F80)
- Using hashicorp/local v2.9.1 from the shared cache directory
hello  Providers are signed by their developers.
If you'd like to know more about provider signing, you can read about it here:
https://opentofu.org/docs/cli/plugins/signing/

OpenTofu has created a lock file .terraform.lock.hcl to record the provider
selections it made above. Include this file in your version control repository
so that OpenTofu can guarantee to make the same selections by default when
you run "tofu init" in the future.

OpenTofu has been successfully initialized!

You may now begin working with OpenTofu. Try running "tofu plan" to see
any changes that are required for your infrastructure. All OpenTofu commands
should now work.

If you ever set or change modules or backend configuration for OpenTofu,
rerun this command to reinitialize your working directory. If you forget, other
commands will detect it and remind you to do so if necessary.
hello  - Fetching hashicorp/local 2.9.1 for linux_amd64...
hello  - Retrieved hashicorp/local 2.9.1 for linux_amd64 (signed, key ID 0C0AF313E5FD9F80)
- Obtained hashicorp/local checksums for linux_amd64; All checksums for this platform were already tracked in the lock file
hello  Success! OpenTofu has validated the lock file and found no need for changes.
hello  OpenTofu used the selected providers to generate the following execution
plan. Resource actions are indicated with the following symbols:
  + create

OpenTofu will perform the following actions:
hello    # local_file.greeting (greeting) will be created
  + resource "local_file" "greeting" {
      + content              = <<-EOT
            Hello, CDK Terrain!
        EOT
      + content_base64sha256 = (known after apply)
      + content_base64sha512 = (known after apply)
      + content_md5          = (known after apply)
      + content_sha1         = (known after apply)
      + content_sha256       = (known after apply)
      + content_sha512       = (known after apply)
      + directory_permission = "0777"
      + file_permission      = "0777"
      + filename             = "greeting.txt"
      + id                   = (known after apply)
    }

Plan: 1 to add, 0 to change, 0 to destroy.

Changes to Outputs:
  + path = "greeting.txt"

─────────────────────────────────────────────────────────────────────────────

Saved the plan to: plan

To perform exactly these actions, run the following command to apply:
    tofu apply "plan"
```

The `hello` at the start of each line is the name of the stack. When you run several stacks at once, it tells you which stack a line of output comes from.

Everything before `OpenTofu used the selected providers to generate the following execution plan.` is the output of `tofu init`. `cdktn diff` first runs `tofu init` in `cdktf.out/stacks/hello/`, which sets up the `backend` (where state is kept) and downloads the providers. Both `cdktn diff` and `cdktn deploy` call `tofu init` on every run, so the same initialization log appears at the top from the second run on. The provider binary goes into a shared cache (`~/.terraform.d/plugin-cache`) and is reused by other projects.

`Plan: 1 to add, 0 to change, 0 to destroy.` is the summary of the plan, and the resource marked `+ create` will be created. The resource heading `local_file.greeting (greeting)` puts the Terraform resource (`local_file.greeting`) next to the ID you gave in the code (`greeting`).

The last line, `Saved the plan to: plan`, is OpenTofu's notice that it saved the plan to a file. `cdktn diff` runs `tofu plan -out plan`, so the plan stays in `cdktf.out/stacks/hello/plan`.

## `cdktn deploy`: apply

`cdktn deploy` shows the same plan, waits for approval, and applies it once approved. On a terminal, it shows the approval choices.

```console
$ cdktn deploy
Plan: 1 to add, 0 to change, 0 to destroy.

Changes to Outputs:
  + path = "greeting.txt"

Do you want to perform these actions?
  OpenTofu will perform the actions described above.
  Only 'yes' will be accepted to approve.
? Please review the diff output above for hello
❯ Approve
  Dismiss
  Stop

Applies the changes outlined in the plan.
↑↓ navigate • ⏎ select
```

Switch between the three choices with the arrow keys. `Approve` applies the plan as shown. `Dismiss` does not apply it and also stops the planning of stacks that depend on this stack. `Stop` does not apply this stack, and it lets the other stacks that are already running go on to the end, but it starts no new stack. In the example above, we pressed `Enter` with `Approve` selected.

The apply finished, so the file now exists.

```console
$ cat cdktf.out/stacks/hello/greeting.txt
Hello, CDK Terrain!
```

`greeting.txt` was created inside `cdktf.out/stacks/hello/` because the relative path you wrote in `filename` of `local_file` is relative to Terraform's working directory, which is the stack's directory.

## Apply a change

Change the code and start again from `diff`. Change the `content` in `main.ts`.

```ts
import { Construct } from "constructs";
import { App, TerraformOutput, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

class MyStack extends TerraformStack {
  constructor(scope: Construct, id: string) {
    super(scope, id);

    new LocalProvider(this, "local");

    const greeting = new File(this, "greeting", {
      filename: "greeting.txt",
      content: "Hello again, CDK Terrain!\n",
    });

    new TerraformOutput(this, "path", { value: greeting.filename });
  }
}

const app = new App();
new MyStack(app, "hello");
app.synth();
```

```console
$ cdktn diff
hello  OpenTofu will perform the following actions:

  # local_file.greeting (greeting) must be replaced
-/+ resource "local_file" "greeting" {
      ~ content              = <<-EOT # forces replacement
          - Hello, CDK Terrain!
          + Hello again, CDK Terrain!
        EOT
      ~ content_base64sha256 = "KdPFouLOY2cC623p4XVegOgvCLKxSRX7JJooVO39dRQ=" -> (known after apply)
      ~ content_base64sha512 = "FyAu8g2c8EznwIwhnYYXbjy98lGsBwpgQJKg4fnwwFDfg9S4Tt5yIyv18l2I2Uyd2Trg7bFFgnAUgGAJUz59pg==" -> (known after apply)
      ~ content_md5          = "eda02f58b9e97610a7815590ba90a7af" -> (known after apply)
      ~ content_sha1         = "50cc2a182121a8317587680380320b79b67fe672" -> (known after apply)
      ~ content_sha256       = "29d3c5a2e2ce636702eb6de9e1755e80e82f08b2b14915fb249a2854edfd7514" -> (known after apply)
      ~ content_sha512       = "17202ef20d9cf04ce7c08c219d86176e3cbdf251ac070a604092a0e1f9f0c050df83d4b84ede72232bf5f25d88d94c9dd93ae0edb145827014806009533e7da6" -> (known after apply)
      ~ id                   = "50cc2a182121a8317587680380320b79b67fe672" -> (known after apply)
        # (3 unchanged attributes hidden)
    }

Plan: 1 to add, 0 to change, 1 to destroy.
```

`local_file` recreates the file when `content` changes. `-/+` in the plan means delete and then create again, and `# forces replacement` points to the attribute that causes it. Apply it.

If you run `cdktn deploy` where it needs the approval choices but standard input is not a terminal, it cannot show them and stops.

```console
$ cdktn deploy < /dev/null
  Only 'yes' will be accepted to approve.

Approval required but stdin is not a TTY. Re-run with --auto-approve. Stopping.
No outputs found.
```

In an environment without a terminal, such as CI, pass `--auto-approve` to skip the approval.

```console
$ cdktn deploy --auto-approve
Apply complete! Resources: 1 added, 0 changed, 1 destroyed.

Outputs:
hello  path = "greeting.txt"
hello
  path = greeting.txt
```

This applies without showing you the plan, so it is safer not to use it when you are trying things by hand. The last line of the output, `path = greeting.txt`, is where `cdktn` prints the stack's output values together.

When there are no changes, `cdktn diff` says so.

```console
$ cdktn diff
hello  local_file.greeting: Refreshing state... [id=50ae5ba8810330bdae0a61bbf38248369561ee69]
hello  No changes. Your infrastructure matches the configuration.
```

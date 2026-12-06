# `cdktn diff` / `cdktn deploy`: 変更を確かめて反映する

`cdktn synth` で設定ができたので、Terraform や OpenTofu が何をするかを確かめてから反映する。

## `cdktn diff`: 計画を見る

`cdktn diff` は、`plan` と同じ働きをする。コマンドの別名として `cdktn plan` も使える。何も変更せずに、実行すると何が起きるかだけを表示する。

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

出力の行頭にある `hello` はスタックの名前である。複数のスタックを同時に動かすと、どのスタックの出力かをこれで見分ける。

`OpenTofu used the selected providers to generate the following execution plan.` の手前までは `tofu init` の出力である。`cdktn diff` は、先に `cdktf.out/stacks/hello/` で `tofu init` を実行して、状態の置き場所（`backend`）の設定とプロバイダーのダウンロードを済ませる。`cdktn diff` も `cdktn deploy` も実行のたびに `tofu init` を呼ぶので、二回目以降も同じ初期化のログが先頭に出る。プロバイダーのバイナリは共有のキャッシュ（`~/.terraform.d/plugin-cache`）に置かれ、別のプロジェクトでも使い回される。

`Plan: 1 to add, 0 to change, 0 to destroy.` が計画の要約で、`+ create` の記号が付いたリソースがこれから作られる。リソースの見出しの `local_file.greeting (greeting)` は Terraform のリソース（`local_file.greeting`）と、コードで付けた ID（`greeting`）を並べたものである。

最後の `Saved the plan to: plan` は、OpenTofu が計画をファイルに保存したという通知である。`cdktn diff` は `tofu plan -out plan` を実行するので、`cdktf.out/stacks/hello/plan` に計画が残る。

## `cdktn deploy`: 反映する

`cdktn deploy` は、同じ計画を表示して承認を待ち、承認されると反映する。端末で実行すると、承認の選択肢が出る。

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

三つの選択肢は矢印キーで切り替える。`Approve` は計画どおりに反映する。`Dismiss` は反映せず、そのスタックに依存するスタックの計画も止める。`Stop` はこのスタックを反映せず、すでに実行中のほかのスタックは最後まで進めるが、新しいスタックは始めない。上の例では `Approve` のまま `Enter` を押した。

反映が済んだので、ファイルができている。

```console
$ cat cdktf.out/stacks/hello/greeting.txt
Hello, CDK Terrain!
```

`greeting.txt` が、`cdktf.out/stacks/hello/` の中にできたのは、`local_file` の `filename` に書いた相対パスが、Terraform の作業ディレクトリ（スタックのディレクトリ）からの相対になるためである。

## 変更を反映する

コードを書き換えて、もう一度 `diff` から始める。`main.ts` の `content` を変える。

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

`local_file` は、`content` が変わるとファイルを作り直す。計画の `-/+` は削除してから作り直すことを示し、`# forces replacement` が、その原因の属性を指している。反映する。

標準入力が端末でない環境で、承認の選択肢が必要な `cdktn deploy` を実行すると、選択肢を出せずに止まる。

```console
$ cdktn deploy < /dev/null
  Only 'yes' will be accepted to approve.

Approval required but stdin is not a TTY. Re-run with --auto-approve. Stopping.
No outputs found.
```

CI のように端末のない環境では、`--auto-approve` を付けて承認を省く。

```console
$ cdktn deploy --auto-approve
Apply complete! Resources: 1 added, 0 changed, 1 destroyed.

Outputs:
hello  path = "greeting.txt"
hello
  path = greeting.txt
```

計画を見ずに反映することになるので、手元で試すときは付けないほうが安全である。出力の最後の `path = greeting.txt` は、`cdktn` がスタックの出力値をまとめて表示したものである。

変更がないときの `cdktn diff` は、変更なしと表示する。

```console
$ cdktn diff
hello  local_file.greeting: Refreshing state... [id=50ae5ba8810330bdae0a61bbf38248369561ee69]
hello  No changes. Your infrastructure matches the configuration.
```

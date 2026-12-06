# バックエンドと状態の共有

スタックの状態をどこに置くかは、Terraform の `backend` で決まる。`cdktn` では、バックエンドのクラスを、スタックの下に一つ置く。置かなければ、スタックは `LocalBackend` を使い、状態をプロジェクトの直下の `terraform.<スタック名>.tfstate` に置く。

## バックエンドのクラス

| クラス | 保存先 |
|---|---|
| `LocalBackend` | ローカルのファイル |
| `S3Backend` | Amazon S3 |
| `GcsBackend` | Google Cloud Storage |
| `AzurermBackend` | Azure Blob Storage |
| `CloudBackend`、`RemoteBackend` | HCP Terraform、Terraform Enterprise |
| `HttpBackend` | HTTP のエンドポイント |
| `ConsulBackend`、`PgBackend`、`CosBackend`、`OssBackend`、`SwiftBackend` | それぞれの保存先 |

どのクラスも `new XxxBackend(stack, { ... })` の形で、設定の項目は Terraform の同名のバックエンドに対応する。次の例は S3 のバックエンドを置いたスタックを合成する。クラウドのアカウントは要らず、合成した `backend` の設定だけを確かめる。

```ts
import { App, S3Backend, TerraformStack } from "cdktn";

const app = new App();
const stack = new TerraformStack(app, "s3");
new S3Backend(stack, {
  bucket: "acme-tfstate",
  key: "prod/s3.tfstate",
  region: "ap-northeast-1",
  encrypt: true,
});
app.synth();
```

```console
$ cdktn synth --app "npx tsx be3.ts" --output s3.out
Generated Terraform code for the stacks: s3
$ jq .terraform.backend s3.out/stacks/s3/cdk.tf.json
{
  "s3": {
    "bucket": "acme-tfstate",
    "encrypt": true,
    "key": "prod/s3.tfstate",
    "region": "ap-northeast-1"
  }
}
```

実際に S3 に状態を置くには、バケットがあり、認証情報が使えることが前提になる。この手順は動かしていない。

## バックエンドを切り替える

バックエンドを書き換えると、状態の保存先が変わる。`LocalBackend` の保存先を変える例で、手順を見る。切り替え前のスタックはバックエンドを持たず、状態を `terraform.be.tfstate` に置いている。

```ts
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App();
const stack = new TerraformStack(app, "be");
new LocalProvider(stack, "local");
new File(stack, "f", { filename: "be.txt", content: "backend\n" });
app.synth();
```

```console
$ cdktn deploy be --app "npx tsx be1.ts" --output be.out --auto-approve
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

保存先を `LocalBackend` で明示する。

```ts
import { App, LocalBackend, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App();
const stack = new TerraformStack(app, "be");
new LocalProvider(stack, "local");
new LocalBackend(stack, { path: "states/be.tfstate" });
new File(stack, "f", { filename: "be.txt", content: "backend\n" });
app.synth();
```

そのまま `cdktn diff` を実行すると、`tofu init` がバックエンドの変更を検出して、止まる。

```console
$ cdktn diff be --app "npx tsx be2.ts" --output be.out
│ Error: Backend configuration changed
│
│ A change in the backend configuration has been detected, which may require
│ migrating existing state.
│
│ If you wish to attempt automatic migration of the state, use "tofu init
│ -migrate-state".
│ If you wish to store the current configuration with no changes to the
│ state, use "tofu init -reconfigure".
```

`--migrate-state` を付けると、`cdktn` は `tofu init -migrate-state` を実行して、状態を新しい保存先へ移す。

```console
$ cdktn diff be --app "npx tsx be2.ts" --output be.out --migrate-state
  Pre-existing state was found while migrating the previous "local" backend to the
  newly configured "local" backend. No existing state was found in the newly
  configured "local" backend. Do you want to copy this state to the new "local"
  backend? Enter "yes" to copy and "no" to start with an empty state.

  Enter a value:
be
be
Successfully configured the backend "local"! OpenTofu will automatically
use this backend unless the backend configuration changes.
be  Initializing provider plugins...
- Reusing previous version of hashicorp/local from the dependency lock file
be  - Using previously-installed hashicorp/local v2.9.1

OpenTofu has been successfully initialized!
```

**`LocalBackend` の `path` に相対パスを渡すと、スタックのディレクトリからの相対になる。** Terraform は `cdktf.out/stacks/be/` を作業ディレクトリにするので、`states/be.tfstate` は `cdktf.out/stacks/be/states/be.tfstate` に置かれる。プロジェクトの直下に置くには、絶対パスを渡す。

```console
$ ls be.out/stacks/be/states
be.tfstate
```

## スタックの間で状態を共有する

あるスタックの出力を別のスタックが読むときは、`terraform_remote_state` データソースを使う。`cdktn` は、スタックの間の参照があると、これを自動で作る（[「`cdktn synth`: Terraform の設定を出力する」](../synth/synth.md)）。自分で書くなら、バックエンドに対応する `TerraformRemoteState` のクラス（ローカルなら `DataTerraformRemoteStateLocal`）を使う。

# リソースを書いて `cdktn synth` する

雛形のスタックは空なので、作るものを足そう。手元にファイルを作る `local` プロバイダーを使う。プロバイダーは `cdktn provider add` で足す。

```console
$ cdktn provider add local
[2026-12-07T07:15:17.141] [INFO] default - Checking whether pre-built provider exists for the following constraints:
  provider: local
  version : latest
  language: typescript
  cdktn   : 0.25.1

[2026-12-07T07:15:17.372] [INFO] default - Found pre-built provider.
Adding package @cdktn/provider-local @ 15.0.0
[2026-12-07T07:15:17.380] [INFO] default - Installing package @cdktn/provider-local @ 15.0.0 using npm.
[2026-12-07T07:15:18.039] [INFO] default - Package installed.
```

`cdktn` は、`local` プロバイダーに対応するビルド済みのパッケージ `@cdktn/provider-local` が npm にあることを確かめて、プロジェクトに入れた。ビルド済みのパッケージがないプロバイダーは、`cdktn` がスキーマからコードを生成する。違いは[「`cdktn provider add`: プロバイダーを足す」](../providers/add.md)で説明する。

**`cdktn provider add` は、`node_modules` から `devDependencies` を消す。** `cdktn` が `NODE_ENV` を `production` にして動くので、そこから呼ばれる `npm install` が開発用の依存を外す。`tsx`、`jest`、`typescript` が無くなり、`npm run test` は `jest: not found` で失敗する。`cdktn synth` は `npx tsx` が `tsx` を取り直すので動く。`npx` のキャッシュに `tsx` がないときは、取得したという警告が `[ERROR]` の行で出る。`provider add` のあとで `npm install` を実行すると、`devDependencies` が戻る。`NODE_ENV=development cdktn provider add local` のように実行すれば、消えない。

`main.ts` を、`local_file` リソースを一つ作るスタックに書き換える。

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
      content: "Hello, CDK Terrain!\n",
    });

    new TerraformOutput(this, "path", { value: greeting.filename });
  }
}

const app = new App();
new MyStack(app, "hello");
app.synth();
```

プロバイダーのパッケージは、リソースやデータソースごとにファイルが分かれている。`local_file` リソースは `@cdktn/provider-local/lib/file` の `File` クラスで、プロバイダー自身は `lib/provider` の `LocalProvider` クラスである。どのクラスもコンストラクターに `(scope, id, 設定)` を渡す。`scope` には、自分が属するスタックを表す `this` を渡す。`id` は、このスタックの中で一意な名前である。`TerraformOutput` は、Terraform の出力値を定義する。

実行する。

```console
$ cdktn synth

Generated Terraform code for the stacks: hello
```

`cdktn synth` は、`cdktf.json` の `app` に書かれたコマンドを実行する。`main.ts` の最後の `app.synth()` が Terraform の設定を `cdktf.out/` に書き出す。

```console
$ ls cdktf.out cdktf.out/stacks/hello
cdktf.out:
manifest.json  stacks

cdktf.out/stacks/hello:
cdk.tf.json  settings.tf.json  settings.tofu.json
```

`manifest.json` はアプリケーション全体の目録で、スタックの名前と置き場所、依存関係が書かれている。スタックごとのディレクトリ `stacks/hello/` には、`cdk.tf.json` が入る。これが Terraform や OpenTofu に渡す設定の本体である。`settings.tf.json` と `settings.tofu.json` は `cdktf.json` の `targetVersions` から作られる `required_version` の制約で、前者は Terraform が、後者は OpenTofu が読む。

```console
$ cat cdktf.out/stacks/hello/cdk.tf.json
{
  "//": {
    "metadata": {
      "backend": "local",
      "stackName": "hello",
      "version": "0.25.1"
    },
    "outputs": {
      "hello": {
        "path": "path"
      }
    }
  },
  "output": {
    "path": {
      "value": "${local_file.greeting.filename}"
    }
  },
  "provider": {
    "local": [
      {}
    ]
  },
  "resource": {
    "local_file": {
      "greeting": {
        "//": {
          "metadata": {
            "path": "hello/greeting",
            "uniqueId": "greeting"
          }
        },
        "content": "Hello, CDK Terrain!\n",
        "filename": "greeting.txt"
      }
    }
  },
  "terraform": {
    "backend": {
      "local": {
        "path": "/home/alice/hello/terraform.hello.tfstate"
      }
    },
    "required_providers": {
      "local": {
        "source": "hashicorp/local",
        "version": "2.9.1"
      }
    }
  }
}
```

`resource` に `local_file` の `greeting` が、`output` に `path` が、`provider` に `local` が、そして `terraform` に `required_providers` と状態の置き場所（`backend`）が書かれている。`"//"` というキーは Terraform には無視されるコメントで、`cdktn` が書き込んだ、元のコンストラクトのパスと一意な ID（`path` と `uniqueId`）を持つ。

コードの `greeting.filename` は JSON では `${local_file.greeting.filename}` という Terraform の式になった。リソースの属性を別のリソースや出力に渡すと、値そのものではなく、Terraform の式が書き出される。この仕組みは[「リソースとデータソース」](../code/resources.md)で説明する。

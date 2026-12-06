# リソースとデータソース

プロバイダーのリソースとデータソースは、どれも同じ形のクラスになっている。`new クラス名(scope, id, 設定)` と書き、設定の項目名は、Terraform の `snake_case` が `camelCase` になる（`file_permission` は `filePermission`）。リソースの属性はプロパティとして読める。

次のスタックには、リソースの属性の参照、依存、ライフサイクル、プロバイダーの切り替え、データソースが一通り入っている。

```ts
import { Construct } from "constructs";
import { App, DataResource, TerraformStack } from "cdktn";
import { DataLocalFile } from "@cdktn/provider-local/lib/data-local-file";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

class ResStack extends TerraformStack {
  constructor(scope: Construct, id: string) {
    super(scope, id);
    new LocalProvider(this, "local");
    const alt = new LocalProvider(this, "alt", { alias: "alt" });

    const greeting = new File(this, "greeting", {
      filename: "greeting.txt",
      content: "Hello\n",
    });
    console.log(greeting.filename);

    new File(this, "copy", {
      filename: "copy.txt",
      content: greeting.content,
      provider: alt,
      dependsOn: [greeting],
      lifecycle: {
        preventDestroy: true,
        ignoreChanges: ["content"],
      },
    });

    const existing = new DataLocalFile(this, "existing", {
      filename: greeting.filename,
    });
    new DataResource(this, "marker", {
      input: { digest: existing.contentSha256 },
    });
  }
}

const app = new App();
new ResStack(app, "res");
app.synth();
```

```console
$ cdktn synth --app "npx tsx res.ts" --output res.out
${TfToken[TOKEN.0]}
Generated Terraform code for the stacks: res
```

## 属性の参照はトークンになる

`console.log(greeting.filename)` が表示したのは、`greeting.txt` ではなく `${TfToken[TOKEN.0]}` だった。リソースの属性は値そのものではなく、Terraform の式を表すトークンを返す。反映が済むまで決まらない値（`id` や、ほかのリソースが作る値）があるので、合成の時点では、値を読めない。トークンは合成のときに Terraform の式（`${local_file.greeting.content}`）に置き換わる。

![アプリケーションの実行時にはトークンを返し、合成で Terraform の式になり、反映のあとで値が決まる](../images/token-resolve.svg)

```console
$ jq '.resource.local_file.copy.content' res.out/stacks/res/cdk.tf.json
"${local_file.greeting.content}"
```

トークンは文字列のように見えるが、中身は式への参照である。`if (greeting.filename === "greeting.txt")` のように、アプリケーションの中で比較しても、意味のある結果にならない。トークンを使った計算は Terraform の関数や演算子に任せる（[「関数と演算子」](functions.md)）。

## `dependsOn`: 依存を明示する

別のリソースの属性を使うと、Terraform が依存を判断して、順番を決める。属性を使わないが順番だけ決めたいときは、`dependsOn` にリソースを渡す。

```console
$ jq '.resource.local_file.copy.depends_on' res.out/stacks/res/cdk.tf.json
[
  "local_file.greeting"
]
```

## `lifecycle`: 作り替えと削除の挙動を決める

`lifecycle` は、Terraform の `lifecycle` ブロックにあたる。

| キー | 内容 |
|---|---|
| `createBeforeDestroy` | 作り替えるときに、新しいリソースを先に作る |
| `preventDestroy` | 削除する計画が立つと、エラーにする |
| `ignoreChanges` | 指定した属性の変更を、計画に含めない。`"all"` で全属性 |
| `replaceTriggeredBy` | 指定したリソースや属性が変わったとき、このリソースを作り替える |
| `precondition`、`postcondition` | 作成の前後に、条件を検査する |

```console
$ jq '.resource.local_file.copy.lifecycle' res.out/stacks/res/cdk.tf.json
{
  "ignore_changes": [
    "content"
  ],
  "prevent_destroy": true
}
```

## `provider`: プロバイダーを切り替える

同じプロバイダーを、別の設定で複数使うときは、`alias` を付けたプロバイダーを作り、リソースの `provider` に渡す。

```console
$ jq '.provider, .resource.local_file.copy.provider' res.out/stacks/res/cdk.tf.json
{
  "local": [
    {},
    {
      "alias": "alt"
    }
  ]
}
"local.alt"
```

## データソース

データソースは既存のものを読み取る。リソースと同じように作り、属性を参照する。`DataLocalFile` は、`local_file` データソースで、`filename` のファイルの内容を読む。

```console
$ jq '.data' res.out/stacks/res/cdk.tf.json
{
  "local_file": {
    "existing": {
      "//": {
        "metadata": {
          "path": "res/existing",
          "uniqueId": "existing"
        }
      },
      "filename": "${local_file.greeting.filename}"
    }
  }
}
```

プロバイダーを必要としないリソースもある。`cdktn` の `DataResource` は、Terraform が組み込みで持つ `terraform_data` で、値を状態に保存したり、ほかのリソースの作り替えのきっかけにしたりする。上の例ではデータソースの `contentSha256` を `input` に保存している。

## メタ引数の一覧

`dependsOn`、`lifecycle`、`provider` のほか、リソースが受け取る引数が四つある。`count` と `forEach` は、データソースにも使える。

| 引数 | 内容 |
|---|---|
| `count`、`forEach` | リソースを複数作る（[「繰り返しと条件」](iterators.md)） |
| `provisioners` | リソースの作成後や削除前にコマンドを実行する。`LocalExecProvisioner`、`RemoteExecProvisioner`、`FileProvisioner` |
| `connection` | `remote-exec` と `file` のプロビジョナーが使う接続。`SSHProvisionerConnection` か `WinrmProvisionerConnection` |

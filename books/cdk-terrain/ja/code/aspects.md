# Aspect、アセット、エスケープハッチ

型付きのクラスで書けない設定や、アプリケーション全体に適用したい規則のために、`cdktn` には、木を走査する Aspect、ファイルを扱うアセット、生成した設定を直接書き換えるエスケープハッチがある。

## `Aspect`: 木を走査して検査する

`Aspect` は、コンストラクトの木を、合成の前にたどる仕組みである。`IAspect` を実装したクラスの `visit` が木のすべてのコンストラクトに対して呼ばれる。`Annotations` で、警告やエラーを記録できる。

次の Aspect は `File` のうち、ファイルの権限が `0644` でないものに警告を付ける。`local_file` の `filePermission` は省くと `0777` になる。

```ts
import {
  Annotations,
  App,
  Aspects,
  IAspect,
  TerraformStack,
} from "cdktn";
import { IConstruct } from "constructs";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

class RequireReadableOnly implements IAspect {
  visit(node: IConstruct) {
    if (node instanceof File && node.filePermissionInput !== "0644") {
      Annotations.of(node).addWarning(
        "file_permission が 0644 ではない。既定の 0777 は実行権限が付く",
      );
    }
  }
}

const app = new App();
const stack = new TerraformStack(app, "asp");
new LocalProvider(stack, "local");
new File(stack, "strict", {
  filename: "strict.txt",
  content: "a",
  filePermission: "0644",
});
new File(stack, "loose", { filename: "loose.txt", content: "b" });
Aspects.of(stack).add(new RequireReadableOnly());
app.synth();
```

```console
$ cdktn synth --app "npx tsx asp.ts" --output asp.out
Generated Terraform code for the stacks: asp
$ jq '.stacks.asp.annotations | map({constructPath, level, message})' asp.out/manifest.json
[
  {
    "constructPath": "asp/loose",
    "level": "@cdktf/warn",
    "message": "file_permission が 0644 ではない。既定の 0777 は実行権限が付く"
  }
]
```

警告は `loose` だけに付いた。`cdktn synth` は、警告を `WARN [パス]: メッセージ` の行としても表示するが、端末ではスピナーの更新で、この行が消えることがあった。`manifest.json` の `annotations` には残る。`strict` を検査するには、`node.filePermissionInput` のように、設定に渡した値を返すプロパティを読む。`node.filePermission` は、反映後の値を表すトークンを返すので、`"0644"` との比較は常に一致しない。

`addError` を使うと、合成を失敗させられる。組織の規則（タグの付け忘れ、公開設定の禁止など）を、反映の前に検査するときに使う。

## `TerraformAsset`: ファイルをスタックに取り込む

`TerraformAsset` は、ローカルのファイルやディレクトリを、スタックのディレクトリの `assets/` にコピーして、そのパスを返す。ローカルモジュールも同じ仕組みでコピーされる。

```ts
import { App, AssetType, TerraformAsset, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App();
const stack = new TerraformStack(app, "asset");
new LocalProvider(stack, "local");
const asset = new TerraformAsset(stack, "modules", {
  path: "./modules/greeting",
  type: AssetType.DIRECTORY,
});
new File(stack, "assetpath", { filename: "asset.txt", content: asset.path });
app.synth();
```

```console
$ cdktn synth --app "npx tsx asset.ts" --output asset.out
Generated Terraform code for the stacks: asset
$ jq '.resource.local_file.assetpath.content' asset.out/stacks/asset/cdk.tf.json
"assets/modules/BFD9E81E47249B202473F4239BE1DB2B"
$ ls asset.out/stacks/asset/assets
modules
```

アセットのディレクトリ名は内容のハッシュから決まる。`cdktf.json` の `canonicalAssetHashes` が `true` のプロジェクトでは、ファイルの種類、権限、アセットのルートからの相対パスも含めたハッシュになり、チェックアウトした場所に依存しない。

## `addOverride`: 生成した設定を書き換える

型付きのクラスが対応していない設定や、プロバイダーのバインディングにない項目は、`addOverride` で、合成した JSON の項目を直接書き換えられる。第一引数はリソースの JSON の中のパスで、第二引数が値である。

```ts
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

const app = new App();
const stack = new TerraformStack(app, "override2");
new LocalProvider(stack, "local");
const file = new File(stack, "f", { filename: "f.txt", content: "a" });
file.addOverride("file_permission", "0600");
file.addOverride("lifecycle.ignore_changes", ["content"]);
app.synth();
```

```console
$ cdktn synth --app "npx tsx override2.ts" --output override2.out
Generated Terraform code for the stacks: override2
$ jq '.resource.local_file.f | {file_permission, lifecycle}' override2.out/stacks/override2/cdk.tf.json
{
  "file_permission": "0600",
  "lifecycle": {
    "ignore_changes": [
      "content"
    ]
  }
}
```

パスは TypeScript のプロパティ名ではなく、Terraform の `snake_case` で書く。`addOverride` は、型の検査を通らない設定を書けるので、`cdktn` が対応するまでの一時的な手段として使う。

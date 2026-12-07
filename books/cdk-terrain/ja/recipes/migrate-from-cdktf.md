# CDKTF から移行する

CDKTF で作ったプロジェクトを、`cdktn` に移すときに変わるのは、パッケージの名前と、`import` の名前、コマンドの名前である。設定ファイル `cdktf.json` と、環境変数の `CDKTF_` 接頭辞は変わらない。リソースの論理 ID も変わらないので、状態もそのまま使える。ここでは、CDKTF 0.21.0 で作って、反映までしたプロジェクトを移す。

```ts
import { Construct } from "constructs";
import { App, TerraformOutput, TerraformStack } from "cdktf";
import { RandomProvider } from "@cdktf/provider-random/lib/provider";
import { StringResource } from "@cdktf/provider-random/lib/string-resource";
import { File } from "@cdktf/provider-local/lib/file";
import { LocalProvider } from "@cdktf/provider-local/lib/provider";

class MyStack extends TerraformStack {
  constructor(scope: Construct, id: string) {
    super(scope, id);
    new RandomProvider(this, "random");
    new LocalProvider(this, "local");
    const token = new StringResource(this, "token", { length: 8, special: false });
    const file = new File(this, "greeting", {
      filename: "greeting.txt",
      content: `token=${token.result}`,
    });
    new TerraformOutput(this, "path", { value: file.filename });
  }
}

const app = new App();
new MyStack(app, "legacy");
app.synth();
```

## 移行前の状態

CDKTF のプロジェクトは `cdktf` と `@cdktf/provider-*` に依存していて、`main.ts` はそれらを読み込んでいる。状態は `terraform.legacy.tfstate` に入っている。

```console
$ cd ~/legacy
$ grep -E '"cdktf|"@cdktf' package.json
    "get": "cdktf get",
    "synth": "cdktf synth",
    "@cdktf/provider-local": "^11.1.1",
    "@cdktf/provider-random": "^12.0.1",
    "cdktf": "^0.21.0",
$ ls terraform.legacy.tfstate
terraform.legacy.tfstate
```

## パッケージと `import` を差し替える

CDKTF のパッケージを外して、対応する `cdktn` のパッケージを入れる。

| CDKTF | CDKTN |
|---|---|
| `cdktf` | `cdktn` |
| `cdktf-cli` | `cdktn-cli` |
| `@cdktf/provider-*` | `@cdktn/provider-*` |

```console
$ npm uninstall cdktf @cdktf/provider-random @cdktf/provider-local --legacy-peer-deps
removed 102 packages in 407ms
$ npm install cdktn @cdktn/provider-random @cdktn/provider-local
added 3 packages in 6s
```

`main.ts` の `import` も書き換える。`cdktf` を `cdktn` に、`@cdktf/provider-` を `@cdktn/provider-` に置き換えるだけで、クラスの名前はそのままである。

```console
$ sed -i 's/from "cdktf"/from "cdktn"/; s#@cdktf/provider-#@cdktn/provider-#' main.ts
$ grep import main.ts
import { Construct } from "constructs";
import { App, TerraformOutput, TerraformStack } from "cdktn";
import { RandomProvider } from "@cdktn/provider-random/lib/provider";
import { StringResource } from "@cdktn/provider-random/lib/string-resource";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";
```

## `cdktn` で差分を確かめる

`cdktf` のコマンドを、`cdktn` に置き換える。まず `cdktn diff` で、既存のリソースに変更がないことを確かめる。このプロジェクトには `targetVersions` がないので、OpenTofu で動かすために、環境変数 `TERRAFORM_BINARY_NAME` を設定している。

```console
$ TERRAFORM_BINARY_NAME=tofu cdktn diff
legacy  random_string.token: Refreshing state... [id=22MrkyGY]
legacy  local_file.greeting: Refreshing state... [id=008d91cef99261e4d57ec907935700e17e4b57f5]
legacy  No changes. Your infrastructure matches the configuration.
```

`No changes.` と出れば、状態とコードが一致している。論理 ID が変わっていないので、Terraform は既存のリソースをそのまま同じものとして扱った。プロバイダーのバージョンが変わったときは、`cdktn` がプロバイダーのロックファイルを更新する。

## 移行で気をつけること

- **TypeScript は 7 未満に固定する。** jsii が TypeScript 7 のネイティブ実装にまだ対応していないので、`cdktn init` のテンプレートは `typescript` を 7 未満に制限している。CDKTF 0.21.0 のテンプレートには制限がなく、最新のバージョンの TypeScript が入って `ts-node` が動かなくなるので、移行するプロジェクトでは、`npm install typescript@5` のように 7 未満に固定する。
- `cdktf.json` の `app` はそのまま使える。`npx ts-node main.ts` のままでも動く。新しいテンプレートは `npx tsx main.ts` を使っている。
- `cdktn` の `targetVersions` と `validateInstalledBinary` は CDKTF の `cdktf.json` にはなかったキーである。必要なら足す（[「`cdktf.json`: プロジェクトの設定ファイル」](../project/config.md)）。
- ほかの言語では、パッケージの名前が次のように変わる。

| 言語 | `cdktn` のパッケージ |
|---|---|
| Python | PyPI の `cdktn`（モジュールは `cdktn`） |
| Java | Maven の `io.cdktn:cdktn` |
| C# | NuGet の `Io.Cdktn` |
| Go | `github.com/open-constructs/cdk-terrain-go/cdktn` |

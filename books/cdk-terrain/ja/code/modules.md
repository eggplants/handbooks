# モジュール

Terraform のモジュールを、`cdktn` のアプリケーションから使う方法は二つある。モジュールの入力と出力に対応するクラスを、`cdktn get` で生成する方法と、クラスを作らずに `TerraformHclModule` で直接呼ぶ方法である。ローカルのディレクトリのモジュールも、レジストリのモジュールも、どちらの方法でも使える。

モジュールの例として、入力 `name` を受け取り、あいさつの文字列を `message` として出力する、小さなモジュールを使う。

```hcl
variable "name" {
  type = string
}

resource "terraform_data" "greeting" {
  input = "Hello, ${var.name}!"
}

output "message" {
  value = terraform_data.greeting.output
}
```

## 生成したクラスで呼ぶ

`cdktf.json` の `terraformModules` にモジュールを書いて、`cdktn get` を実行する（[「`cdktn get`: バインディングを生成する」](../providers/get.md)）。

```console
$ jq '.terraformModules = ["./modules/greeting"]' cdktf.json > cdktf.json.new && mv cdktf.json.new cdktf.json
$ cdktn get
Generated typescript constructs in the output directory: .gen
```

`.gen/modules/` の下に、`Greeting` クラスができる。モジュールの `variable` が設定の項目に、`output` が `...Output` で終わるプロパティになる。

## `TerraformHclModule`: クラスを作らずに呼ぶ

`TerraformHclModule` は、`source` に指定したモジュールを、型のない入力と出力で呼ぶ。`cdktn get` が要らないので、モジュールを一度だけ使うときに手軽である。入力は `variables` に渡し、出力は `getString` などで読む。

```ts
import {
  App,
  TerraformHclModule,
  TerraformOutput,
  TerraformStack,
} from "cdktn";
import { Greeting } from "./.gen/modules/modules/greeting";

const app = new App();
const stack = new TerraformStack(app, "mod");

const generated = new Greeting(stack, "generated", { name: "world" });
const raw = new TerraformHclModule(stack, "raw", {
  source: "./modules/greeting",
  variables: { name: "again" },
});

new TerraformOutput(stack, "generated_message", {
  value: generated.messageOutput,
});
new TerraformOutput(stack, "raw_message", { value: raw.getString("message") });
app.synth();
```

```console
$ cdktn synth --app "npx tsx mod.ts" --output mod.out
Generated Terraform code for the stacks: mod
$ jq '.module | map_values({name, source})' mod.out/stacks/mod/cdk.tf.json
{
  "generated": {
    "name": "world",
    "source": "./assets/__cdktf_module_asset_26CE565C/BFD9E81E47249B202473F4239BE1DB2B"
  },
  "raw": {
    "name": "again",
    "source": "./assets/__cdktf_module_asset_26CE565C/BFD9E81E47249B202473F4239BE1DB2B"
  }
}
```

どちらのクラスもモジュールの `source` を、スタックのディレクトリの下の `assets/` にコピーしたものに書き換えている。ローカルのモジュールは、`cdktf.out/stacks/mod/` を作業ディレクトリにして Terraform が読むので、元の相対パスのままでは見つからないからである。

```console
$ ls mod.out/stacks/mod
assets  cdk.tf.json  settings.tf.json  settings.tofu.json
$ cdktn deploy mod --app "npx tsx mod.ts" --output mod.out --auto-approve
raw_message = "Hello, again!"
mod
  generated_message = Hello, world!
  raw_message = Hello, again!
```

## どちらを使うか

生成したクラスは、入力の名前と型がコードの補完と型検査の対象になり、出力が名前付きのプロパティになる。モジュールを書き換えたときは、`cdktn get` で作り直す。`TerraformHclModule` は、生成の手間がなく、入力や出力の名前を文字列で渡す。使うモジュールが少なく、型検査よりも手軽さを取りたいときに向く。

レジストリのモジュールは `terraformModules` に `名前空間/名前/プロバイダー@バージョン制約` の形で書けば、同じように `cdktn get` でクラスを生成できる。たとえば `hashicorp/dir/template@~> 1.0` からは、`Dir` クラスができる。

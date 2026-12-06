# 変数、出力、ローカル値

Terraform の `variable`、`output`、`locals` は、`TerraformVariable`、`TerraformOutput`、`TerraformLocal` に対応する。どれも `(scope, id, 設定)` の形で、スタックの下に置く。

```ts
import {
  App,
  TerraformLocal,
  TerraformOutput,
  TerraformStack,
  TerraformVariable,
  VariableType,
} from "cdktn";

const app = new App();
const stack = new TerraformStack(app, "vars");

const env = new TerraformVariable(stack, "env", {
  type: VariableType.STRING,
  default: "dev",
  description: "デプロイ先の環境",
});
env.addValidation({
  condition: `\${contains(["dev", "staging", "prod"], var.env)}`,
  errorMessage: "env は dev、staging、prod のどれかにする",
});

const token = new TerraformVariable(stack, "api_token", {
  type: VariableType.STRING,
  sensitive: true,
  nullable: false,
});

const prefix = new TerraformLocal(stack, "prefix", `app-${env.stringValue}`);

new TerraformOutput(stack, "name", {
  value: prefix.asString,
  description: "リソース名の接頭辞",
});
new TerraformOutput(stack, "token_length", {
  value: token.stringValue,
  sensitive: true,
});
app.synth();
```

```console
$ cdktn synth --app "npx tsx vars.ts" --output vars.out
Generated Terraform code for the stacks: vars
$ jq '{variable, locals, output}' vars.out/stacks/vars/cdk.tf.json
{
  "variable": {
    "api_token": {
      "nullable": false,
      "sensitive": true,
      "type": "string"
    },
    "env": {
      "default": "dev",
      "description": "デプロイ先の環境",
      "type": "string",
      "validation": [
        {
          "condition": "${contains([\"dev\", \"staging\", \"prod\"], var.env)}",
          "error_message": "env は dev、staging、prod のどれかにする"
        }
      ]
    }
  },
  "locals": {
    "prefix": "app-${var.env}"
  },
  "output": {
    "name": {
      "description": "リソース名の接頭辞",
      "value": "${local.prefix}"
    },
    "token_length": {
      "sensitive": true,
      "value": "${var.api_token}"
    }
  }
}
```

## `TerraformVariable`: 入力を受け取る

`type` には `VariableType` の定数（`STRING`、`NUMBER`、`BOOL` など）か、`VariableType.list("string")` のような関数を渡す。`default` を省くと、値の指定が必須になる。`sensitive` を `true` にすると、`plan` の出力で値が伏せられる。`nullable: false` は、`null` の指定を拒む。`addValidation` は、値の検査を追加する。`condition` には Terraform の式を文字列で書く。TypeScript のテンプレート文字列では、`${` が展開されてしまうので、`\${...}` と書いて文字として残す。

変数の値は型ごとのプロパティで読む。

| プロパティ | 型 |
|---|---|
| `stringValue` | 文字列 |
| `numberValue` | 数値 |
| `listValue` | 文字列のリスト |
| `booleanValue` | 真偽値 |
| `value` | 型を決めない値 |

どれも、アプリケーションを実行する時点の値ではなく、Terraform の式（`var.env`）を表すトークンである。反映のときの値は `--var` などで渡す（[「`--var` / `--var-file`: 変数を渡す」](../deploy/variables.md)）。

## `TerraformLocal`: 式に名前を付ける

`TerraformLocal` は、Terraform の `locals` で、式に名前を付けて使い回す。値は `asString`、`asNumber`、`asList`、`asStringMap` などで、型を指定して読む。TypeScript の変数に入れた値と違い、`TerraformLocal` は Terraform の側にも名前が残るので、`tofu console` などで確かめられる。アプリケーションの中だけで使う値は、TypeScript の変数で足りる。

## `TerraformOutput`: 値を取り出す

`TerraformOutput` の `value` にはリソースの属性や変数、式を渡す。`description` と `sensitive` に加えて、`dependsOn` と、出力の値を検査する `precondition` がある。

出力の名前は `id` から決まる。スタックの直下に置いた出力は `id` のままで、自作のコンストラクトの中に置いた出力は、リソースと同じように、パスから作った名前になる。名前を固定したいときは `staticId: true` を渡す。

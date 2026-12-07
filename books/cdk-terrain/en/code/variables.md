# Variables, outputs, and locals

Terraform's `variable`, `output`, and `locals` correspond to `TerraformVariable`, `TerraformOutput`, and `TerraformLocal`. All of them take the form `(scope, id, config)` and sit under a stack.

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
  description: "Environment to deploy to",
});
env.addValidation({
  condition: `\${contains(["dev", "staging", "prod"], var.env)}`,
  errorMessage: "env must be one of dev, staging, and prod",
});

const token = new TerraformVariable(stack, "api_token", {
  type: VariableType.STRING,
  sensitive: true,
  nullable: false,
});

const prefix = new TerraformLocal(stack, "prefix", `app-${env.stringValue}`);

new TerraformOutput(stack, "name", {
  value: prefix.asString,
  description: "Prefix of resource names",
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
      "description": "Environment to deploy to",
      "type": "string",
      "validation": [
        {
          "condition": "${contains([\"dev\", \"staging\", \"prod\"], var.env)}",
          "error_message": "env must be one of dev, staging, and prod"
        }
      ]
    }
  },
  "locals": {
    "prefix": "app-${var.env}"
  },
  "output": {
    "name": {
      "description": "Prefix of resource names",
      "value": "${local.prefix}"
    },
    "token_length": {
      "sensitive": true,
      "value": "${var.api_token}"
    }
  }
}
```

## `TerraformVariable`: receive input

`type` takes a constant of `VariableType` (`STRING`, `NUMBER`, `BOOL`, and so on) or a function such as `VariableType.list("string")`. If you omit `default`, a value must be supplied. If `sensitive` is `true`, the value is hidden in the output of `plan`. `nullable: false` rejects `null`. `addValidation` adds a check on the value. Write the Terraform expression in `condition` as a string. In a TypeScript template literal, `${` would be expanded, so write `\${...}` to keep it as literal characters.

You read a variable's value through a property for its type.

| Property | Type |
|---|---|
| `stringValue` | String |
| `numberValue` | Number |
| `listValue` | List of strings |
| `booleanValue` | Boolean |
| `value` | A value with no declared type |

All of them are tokens that stand for a Terraform expression (`var.env`), not the value at the time the application runs. You pass the value at apply time with `--var` and the like ([`--var` / `--var-file`: pass variables](../deploy/variables.md)).

## `TerraformLocal`: name an expression

`TerraformLocal` is Terraform's `locals`, which gives a name to an expression so that you can reuse it. You read the value with `asString`, `asNumber`, `asList`, `asStringMap`, and so on, specifying the type. Unlike a value held in a TypeScript variable, a `TerraformLocal` keeps its name on the Terraform side too, so you can check it with `tofu console` and the like. A value used only inside the application is fine as a TypeScript variable.

## `TerraformOutput`: read values out

Pass an attribute of a resource, a variable, or an expression to the `value` of `TerraformOutput`. Besides `description` and `sensitive`, it has `dependsOn` and `precondition`, which checks the output's value.

The name of an output is decided from its `id`. An output placed directly under the stack keeps its `id`, and an output placed inside your own construct gets a name built from the path, like a resource. To fix the name, pass `staticId: true`.

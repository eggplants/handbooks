# `--var` / `--var-file`: pass variables

If a stack has a `TerraformVariable`, you can pass its value on the command line. These options work with `diff`, `deploy`, and `destroy`.

```console
$ cd ~/multi
$ cdktn diff base --var region=eu-west-1
          - region=us-east-1
          + region=eu-west-1
Plan: 1 to add, 0 to change, 1 to destroy.
```

You can write `--var` as many times as you like, in the form `name=value`. When there are many variables, pass a file with `--var-file`.

```console
$ printf 'region = "ap-south-1"\n' > prod.tfvars
$ cdktn diff base --var-file prod.tfvars
          - region=us-east-1
          + region=ap-south-1
Plan: 1 to add, 0 to change, 1 to destroy.
```

## Files that are loaded automatically

`cdktn` automatically loads `terraform.tfvars`, `terraform.tfvars.json`, `*.auto.tfvars`, and `*.auto.tfvars.json` in the project root. You do not need to pass them with `--var-file`.

```console
$ printf 'region = "from-root-tfvars"\n' > terraform.tfvars
$ cdktn diff base
          - region=us-east-1
          + region=from-root-tfvars
Plan: 1 to add, 0 to change, 1 to destroy.
$ rm terraform.tfvars
```

Terraform's working directory is `cdktf.out/stacks/<name>/`, but `cdktn` turns the files in the project root into absolute paths and passes them as `-var-file`. Terraform also reads a `terraform.tfvars` in the stack directory automatically. If the same variable appears in both, the value from the root file passed with `-var-file` is used. `cdktf.out/` is a directory that is rewritten on every synthesis, so keep your value files in the root.

## Order of precedence

When you pass the same variable in several ways, the order in which `cdktn` hands them to Terraform decides. `--var` comes first, and the automatically loaded files and `--var-file` come after it. Terraform gives priority to whatever comes later. So if you pass the same variable with both `--var` and `--var-file`, the value from `--var-file` is used, no matter which you write first.

```console
$ cdktn diff base --var-file ./prod.tfvars --var region=x
          - region=us-east-1
          + region=ap-south-1
```

You can also use the environment variable `TF_VAR_<name>`. Terraform reads it directly, without going through `cdktn`.

```console
$ TF_VAR_region=from-env cdktn diff base
          - region=us-east-1
          + region=from-env
```

## When to use variables

Use `TerraformVariable` for a value that Terraform decides when it applies, not at synthesis time. Keep a value you can decide at synthesis time in a TypeScript variable, which type checking and tests cover. [Variables, outputs, and locals](../code/variables.md) explains how to write a `TerraformVariable`.

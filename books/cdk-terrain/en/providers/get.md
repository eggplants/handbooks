# `cdktn get`: generate bindings

`cdktn get` fetches the schemas of the providers and modules written in `terraformProviders` and `terraformModules` in `cdktf.json`, and generates the classes your application uses in `.gen/`. When `cdktn provider add` adds a local provider, it runs this `cdktn get` automatically. You run it yourself in cases like these:

- You edited `cdktf.json` by hand to add a provider or module or to change a version constraint
- You have just cloned the project from Git and `.gen/` does not exist
- You upgraded `cdktn` and want to regenerate the bindings

## What is in `.gen/`

```console
$ cd ~/providers-demo
$ cdktn get

Generated typescript constructs in the output directory: .gen
$ ls -A .gen
constraints.json  providers  versions.json
$ cat .gen/constraints.json
{
  "cdktf": "0.25.1",
  "providers": {
    "archive": "~> 2.8",
    "time": "~>0.12"
  },
  "targetVersions": {
    "opentofu": ">=1.6.0"
  },
  "cli": {
    "name": "opentofu",
    "version": "1.13.10"
  }
}
```

Provider classes go under `.gen/providers/<name>/`, and module classes go under `.gen/modules/`. `constraints.json` records the version of `cdktn` used for generation, the provider constraints, `targetVersions`, and the CLI that was called. `versions.json` holds the versions of the providers that were generated.

```console
$ cat .gen/versions.json
{
  "registry.opentofu.org/hashicorp/archive": "2.8.1",
  "registry.opentofu.org/hashicorp/time": "0.14.2"
}
```

## Without `.gen/`, synthesis fails

In a project whose `cdktf.json` lists providers or modules, if `.gen/` does not exist, `cdktn synth` stops before it runs the application.

```console
$ mv .gen .gen-away
$ cdktn synth
Usage Error: synthesis failed, run "cdktn get" to generate providers in .gen
```

If you regenerate it with `cdktn get`, synthesis works.

```console
$ cdktn get

Generated typescript constructs in the output directory: .gen
$ cdktn synth

Generated Terraform code for the stacks: providers-demo
```

The `.gitignore` that `cdktn init` creates excludes `.gen`. On the other hand, the `help` file that `cdktn init` also creates says you should check `.gen/` in. Which one to follow is up to each project, but if you keep it excluded, run `cdktn get` before `cdktn synth` in CI and wherever you clone the project.

## Options

| Option | Contents |
|---|---|
| `-o`, `--output` | Where the bindings go. `codeMakerOutput` in `cdktf.json`, or `.gen` if that is absent |
| `-l`, `--language` | The language to generate. Defaults to `language` in `cdktf.json` |
| `--force` | Regenerates all constructs |
| `--parallelism` | The number of providers and modules generated at the same time. It matters only for languages other than TypeScript. The default is unlimited (`-1`) |
| `--show-performance-info` | Shows the execution time and memory usage |

With `--show-performance-info`, the execution time and memory information appear at the end.

```console
$ cdktn get --show-performance-info
[2026-12-07T07:17:26.546] [INFO] default - Command took 0.21s with NaNGb of memory on average and -InfinityGb of memory at peak
```

In the environment where this book was written, the memory values were `NaNGb` and `-InfinityGb`. The execution time is readable.

## Bindings for modules

In `terraformModules` you can write modules from a local directory and modules from the registry. Specify a local module with a path that starts with `./` or `../`. A registry module has the form `namespace/name/provider@version-constraint`.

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

```console
$ jq '.terraformModules = ["./modules/greeting", "hashicorp/dir/template@~> 1.0"]' cdktf.json > cdktf.json.new && mv cdktf.json.new cdktf.json
$ cdktn get

Generated typescript constructs in the output directory: .gen
$ find .gen/modules -type f
.gen/modules/hashicorp/template/dir.ts
.gen/modules/modules/greeting.ts
```

The classes `Greeting` and `Dir` now exist under `.gen/modules/`. In a generated class, a `variable` of the module becomes a setting, and an `output` becomes a property whose name ends in `...Output`.

```console
$ sed -n '/^export interface/,/^}/p;/^export class/,/^  public constructor/p' .gen/modules/modules/greeting.ts
export interface GreetingConfig extends TerraformModuleUserConfig {
  /**
  */
  readonly name: string;
}
export class Greeting extends TerraformModule {
  private readonly inputs: { [name: string]: any } = { };
  public constructor(scope: Construct, id: string, config: GreetingConfig) {
```

How to use the module classes is explained in [Modules](../code/modules.md).

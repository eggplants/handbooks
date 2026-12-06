# `cdktn deploy`: apply

`cdktn deploy` shows the same plan as `cdktn diff`, waits for approval, and runs `apply` once you approve. The basic usage was explained in [`cdktn diff` / `cdktn deploy`: check changes and apply them](../basics/deploy.md). Here we explain what happens when there is more than one stack, and the options.

## Specify the stacks

`cdktn deploy` takes the stacks to apply by name. You can pass several at once.

```console
$ cd ~/multi
$ cdktn deploy base app --auto-approve
base  local_file.base-conf: Creating...
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
app  local_file.app-conf: Creating...
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
```

`base` was applied first, and `app` was applied after it. The order follows the dependencies, not the order of the names, so `cdktn deploy app base` gives the same result. To target all stacks, pass `*`. Quote it so that the shell does not expand it.

```console
$ cdktn deploy "*" --auto-approve
base  No changes. Your infrastructure matches the configuration.
Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
app  No changes. Your infrastructure matches the configuration.
Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
```

## `--ignore-missing-stack-dependencies`: ignore dependencies

If you try to apply only `app`, the `base` it depends on is not among the targets, so `cdktn` stops before it runs.

```console
$ cdktn deploy app --auto-approve

Usage Error: The following dependencies are not included in the stacks to run: base. Either add them or add the --ignore-missing-stack-dependencies flag.
```

When `base` is already applied and you want to run only `app` this time, pass `--ignore-missing-stack-dependencies` to skip the dependency check.

```console
$ cdktn deploy app --auto-approve --ignore-missing-stack-dependencies
app  No changes. Your infrastructure matches the configuration.
Apply complete! Resources: 0 added, 0 changed, 0 destroyed.
```

The dependency check is meant to catch a stack you left out. It does not check whether `base` has been applied. Use the option only when you know the dependency is already up to date.

## Approval is requested for each stack

If you apply several stacks without `--auto-approve`, the approval choices (`Approve`, `Dismiss`, and `Stop`) appear for each stack. The message of the choices includes the name of the target stack. If you choose `Dismiss`, that stack is not applied, and the planning of the stacks that depend on it also stops.

## Options

| Option | Contents |
|---|---|
| `--auto-approve` | Applies without asking for approval |
| `--ignore-missing-stack-dependencies` | Skips the check that the dependencies of the specified stacks are included in the specification |
| `--parallelism` | The number of stacks to apply at the same time. The default is unlimited (`-1`) |
| `--terraform-parallelism` | The value passed to Terraform's `-parallelism`. The parallelism of resources inside a stack |
| `--refresh-only` | Makes the plan a "refresh-only" plan, which only records changes made outside Terraform in the state |
| `--outputs-file`, `--outputs-file-include-sensitive-outputs` | Writes output values to a file ([`--outputs-file` / `cdktn output`: read outputs](output.md)) |
| `--var`, `--var-file` | Passes variable values ([`--var` / `--var-file`: pass variables](variables.md)) |
| `--skip-synth` | Skips synthesis |
| `--skip-provider-lock` | Stops `providers lock` from running |
| `--migrate-state` | Approves a state migration after you switch backends |
| `--no-color` | Prints no colors or decorations |

`--parallelism` and `--terraform-parallelism` are both about parallelism, but they apply to different things. The former is the number of stacks that `cdktn` runs at the same time, and the latter is the number of resources that Terraform handles at the same time inside one stack. `cdktn deploy` also has the alias `apply`.

## `--migrate-state`: after you switch backends

If you change the backend in `main.ts`, the place where state is saved changes. If you pass `--migrate-state` on the first run after you switch backends, `cdktn` passes `-migrate-state` to `tofu init` and approves moving the state to the new location. Switching backends is explained in [Backends and sharing state](../code/backends.md).

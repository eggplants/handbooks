# `cdktn destroy`: clean up

`cdktn destroy` deletes the resources that the specified stacks manage. The basic usage was explained in [`cdktn destroy`: clean up what you created](../basics/destroy.md).

## Do not remove only the stack that is depended on

Just as `deploy` checks dependencies, `destroy` checks them too. If you try to remove only `base`, which `app` depends on, `cdktn` stops with an error saying that a stack that depends on `base` is not among the targets.

```console
$ cd ~/multi
$ cdktn destroy base --auto-approve

Usage Error: The following dependant stacks are not included in the stacks to run: app. Either add them or add the --ignore-missing-stack-dependencies flag.
```

`app` reads outputs from the state of `base`. If you remove only `base`, those outputs disappear. To remove all the stacks, pass `*`. The stack that depends on the others (`app`) is removed first.

```console
$ cdktn destroy "*" --auto-approve
app  local_file.app-conf: Destroying... [id=9566be1260703fee723c435da9aca1feac918af0]
Destroy complete! Resources: 1 destroyed.
base  local_file.base-conf: Destroying... [id=5cf2beb112ba035f816c10c29695b2b083601dcc]
Destroy complete! Resources: 1 destroyed.
```

If you pass `--ignore-missing-stack-dependencies`, this check is skipped. Use it when, for example, the stack that depends on the others has already been removed by some other means.

## Options

The options of `cdktn destroy` are those of `cdktn deploy` without `--refresh-only`, `--outputs-file`, and `--outputs-file-include-sensitive-outputs`.

| Option | Contents |
|---|---|
| `--auto-approve` | Deletes without asking for approval |
| `--ignore-missing-stack-dependencies` | Skips the check that the stacks that depend on the specified stacks are included in the specification |
| `--parallelism`, `--terraform-parallelism` | Parallelism. They mean the same as in [`cdktn deploy`: apply](deploy.md) |
| `--var`, `--var-file` | Passes variable values |
| `--skip-synth`, `--skip-provider-lock` | Skips synthesis and `providers lock` |
| `--migrate-state` | Approves a state migration after you switch backends |
| `--no-color` | Prints no colors or decorations |

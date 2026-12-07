# Applying changes

`cdktn diff`, `cdktn deploy`, and `cdktn destroy` all work in the same way. First they synthesize, as `cdktn synth` does (you can skip this with `--skip-synth`), and then, for each synthesized stack, they call Terraform or OpenTofu in `cdktf.out/stacks/<name>/`. They run `init` to prepare the providers, and then `plan` for `diff`, `apply` after waiting for approval for `deploy`, and `destroy` for `destroy`.

![`deploy` goes from the stack that is depended on, and `destroy` goes from the stack that depends on it.](../images/stack-order.svg)

When stacks depend on each other, the order of execution is fixed. `deploy` applies the stack that is depended on (`base` in the figure) first and the stack that depends on it (`app`) afterward. `destroy` is the reverse: it cleans up `app` first and then `base`. The dependencies are recorded in `dependencies` in `manifest.json`, and `cdktn` finds them automatically from the outputs and references between stacks.

In an application with more than one stack, you pass the name of the target stack as the argument of the command. If you pass `*`, all stacks are targeted. When there is only one stack, you can omit the name.

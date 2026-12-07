# `cdktn list`: list the stacks

When you want to know how many stacks an application has and what they are called, use `cdktn list`. You can also use it to check a name before you pass it to `cdktn diff` or `cdktn deploy`.

```console
$ cd ~/multi
$ cdktn list

Stack name                              Path
app                                     cdktf.out/stacks/app
base                                    cdktf.out/stacks/base
```

`Path` is where the synthesized stack is placed. `cdktn list` runs the application, synthesizes the stacks, and then reads `manifest.json` to build the list. You can change the output directory with `-o` or `--output`.

```console
$ cdktn list --output list-only.out

Stack name                              Path
app                                     list-only.out/stacks/app
base                                    list-only.out/stacks/base
```

You can also change the command that runs the application with `-a` or `--app`.

Shell completion does not call `cdktn list`; it reads the stack names from `cdktf.out/manifest.json`. So to complete the arguments of `cdktn diff` and `cdktn deploy` with stack names, run `cdktn synth` once first (see [Installing `cdktn`](../intro/install.md) for how to set up completion).

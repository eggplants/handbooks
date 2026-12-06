# Installing `cdktn`

The `cdktn` command is distributed as an npm package named `cdktn-cli`. If Node.js is installed, you can install it with npm.

## `npm`

Install it globally.

```console
$ npm install --global cdktn-cli@0.25.1

added 249 packages in 7s
```

If you write `cdktn-cli` without a version, you get the latest version at the time. To try the same 0.25.1 as this book, add the version as above.

## Homebrew

You can also install it from a Homebrew tap.

```console
$ brew install open-constructs/tap/cdktn
```

The book did not run the Homebrew installation. At the time of writing (December 2026), the tap's formula pointed to `cdktn-cli` 0.22.1 and Node.js 20. That does not match the Node.js 22.23.4 or later that 0.25.1 requires, so if you install with Homebrew, check the version with `cdktn --version`.

## Check the installation

Check the version with `--version` and see the list of commands with `--help`.

```console
$ cdktn --version
0.25.1
$ cdktn --help
cdktn

Commands:
  cdktn init                Create a new cdktn project from a template.
  cdktn get                 Generate CDK Constructs for Terraform providers and modules.
  cdktn convert             Converts a single file of HCL configuration to CDK Terrain. Takes the
                            file to be converted on stdin.
  cdktn deploy [stacks...]  Deploy the given stacks                                 [aliases: apply]
  cdktn destroy [stacks..]  Destroy the given stacks
  cdktn diff [stack]        Perform a diff (terraform plan) for the given stack      [aliases: plan]
  cdktn list                List stacks in app.
  cdktn login               Retrieves an API token to connect to Terraform Cloud or Terraform
                            Enterprise.
  cdktn synth               Synthesizes Terraform code for the given app in a directory.
                                                                               [aliases: synthesize]
  cdktn watch [stacks..]    [experimental] Watch for file changes and automatically trigger a deploy
  cdktn output [stacks..]   Prints the output of stacks                           [aliases: outputs]
```

`cdktn completion` prints a shell completion script. If you append the output to your shell configuration file, stack names for `cdktn diff` and similar commands are completed as well.

```console
$ cdktn completion
###-begin-cdktn-completions-###
#
# yargs command completion script
#
# Installation: /home/alice/.npm-global/bin/cdktn completion >> ~/.bashrc
```

The comment at the top of the output shows where to append it: `~/.bashrc` for bash and `~/.zshrc` for zsh.

```console
$ cdktn completion >> ~/.bashrc
```

## The `cdktn` library in a project

`cdktn init` writes the same version of `cdktn` as the `cdktn-cli` you ran into the project's `package.json` (`"cdktn": "^0.25.1"` for 0.25.1). To upgrade the library, run `npm run upgrade` in the project. This script only updates `cdktn` and `cdktn-cli` inside the project's `node_modules`, so the `cdktn` command on your PATH stays at the global version. To upgrade it too, reinstall the global `cdktn-cli` as well.

# Introduction

You create the same infrastructure in three environments: `dev`, `staging`, and `prod`. Only the names and numbers differ, yet the Terraform configuration repeats the resource blocks three times. `for_each` and `dynamic` blocks can fold the repetition, but the expressions get harder to read as conditions pile up.

![On the left, HCL blocks copied for each environment. On the right, one piece of code that generates the three environments.](images/before-after.svg)

CDK Terrain (`cdktn`) lets you write Terraform configuration in code such as TypeScript or Python. Loops, conditions, functions, and types work as they do in any program. Running the code writes the Terraform configuration as JSON, and Terraform or OpenTofu applies it, as before. So you keep the whole Terraform ecosystem, including providers and state management, and change only the language you write the configuration in.

## Intended readers

This book assumes you have used `plan` and `apply`, providers, and state in Terraform or OpenTofu. It explains the application mainly in TypeScript and includes one Python example. You only need to read basic TypeScript.

## Version covered

The explanations and examples in this book are based on CDK Terrain 0.25.1 (released on November 19, 2026). You can check your own version with `cdktn --version`.

The examples ran with OpenTofu 1.13.10 and Node.js 24.22.2 on Linux (x64). The examples that switch to Terraform (such as [Switch between OpenTofu and Terraform](recipes/engines.md)) also used Terraform 1.17.2. They ran with settings that install only versions published at least seven days earlier (`min-release-age=7` for npm and `PIP_UPLOADED_PRIOR_TO=P7D` for pip), so the book covers 0.25.1, not 0.25.2, which was the latest version at the time of writing. The environment variables `CHECKPOINT_DISABLE` and `DISABLE_VERSION_CHECK` were also set, which turns off usage telemetry and the check for new versions.

## Conventions

Lines you type start with `$`, so you can tell them from the output. The examples use `alice` as the login name and `/home/alice` as the home directory. They run in projects under the home directory, such as `~/hello`.

```console
$ cdktn --version
0.25.1
```

Long output is trimmed to the part that matters, and the text says which part it shows. Log lines with a timestamp, such as `[2026-12-07T06:23:09.166] [INFO]`, contain the date and time of the run.

## How to read this book

The chapter [Basic usage](basics/README.md) in Part 1 covers daily work. It goes through one full cycle: create a project with `cdktn init`, write `main.ts`, check it with `cdktn synth` and `cdktn diff`, and apply it with `cdktn deploy`.

Part 2 has one chapter for each group of commands and explains them option by option: creating a project, providers and modules, synthesis, applying changes, and the other commands. Part 3 covers how to write application code: stacks, resources, variables, functions, loops, modules, backends, aspects, and assets. Part 4 covers testing and recipes such as migrating from CDKTF. The appendix collects the `cdktf.json` keys, the environment variables, and the name mapping from CDKTF. From Part 2 on, you can look things up where you need them.

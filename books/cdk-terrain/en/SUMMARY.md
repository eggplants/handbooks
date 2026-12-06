# Summary

- [Introduction](README.md)

## Part 1: Getting started

- [Overview](intro/README.md)
  - [What is `cdktn`](intro/what-is-cdktn.md)
  - [Requirements](intro/requirements.md)
  - [Installing `cdktn`](intro/install.md)
- [Basic usage](basics/README.md)
  - [`cdktn init`: create a project](basics/init.md)
  - [Write resources and run `cdktn synth`](basics/synth.md)
  - [`cdktn diff` / `cdktn deploy`: check changes and apply them](basics/deploy.md)
  - [`cdktn destroy`: clean up what you created](basics/destroy.md)

## Part 2: Commands

- [Creating a project](project/README.md)
  - [`--template`: choose a template](project/template.md)
  - [`--local` / `--target`: choose where state lives and which engine runs the project](project/local-target.md)
  - [`--from-terraform-project`: start from an existing Terraform project](project/from-terraform-project.md)
  - [`cdktf.json`: the project configuration file](project/config.md)
- [Providers and modules](providers/README.md)
  - [`cdktn provider add`: add a provider](providers/add.md)
  - [`cdktn provider list` / `cdktn provider upgrade`](providers/list-upgrade.md)
  - [`cdktn get`: generate bindings](providers/get.md)
- [Synthesis](synth/README.md)
  - [`cdktn synth`: write the Terraform configuration](synth/synth.md)
  - [`--hcl`: write HCL](synth/hcl.md)
  - [`cdktn list`: list the stacks](synth/list.md)
- [Applying changes](deploy/README.md)
  - [`cdktn diff`: check changes](deploy/diff.md)
  - [`cdktn deploy`: apply](deploy/deploy.md)
  - [`--var` / `--var-file`: pass variables](deploy/variables.md)
  - [`--outputs-file` / `cdktn output`: read outputs](deploy/output.md)
  - [`cdktn destroy`: clean up](deploy/destroy.md)
- [Other commands](misc/README.md)
  - [`cdktn convert`: convert HCL to code](misc/convert.md)
  - [`cdktn watch`: apply on every change](misc/watch.md)
  - [`cdktn debug`: print environment information](misc/debug.md)
  - [`cdktn login`: log in to HCP Terraform](misc/login.md)

## Part 3: Writing code

- [Stacks and constructs](code/constructs.md)
- [Resources and data sources](code/resources.md)
- [Variables, outputs, and locals](code/variables.md)
- [Functions and operators](code/functions.md)
- [Loops and conditions](code/iterators.md)
- [Modules](code/modules.md)
- [Backends and sharing state](code/backends.md)
- [Aspects, assets, and escape hatches](code/aspects.md)

## Part 4: Testing and recipes

- [Testing](test/README.md)
- [Recipes](recipes/README.md)
  - [Migrate from CDKTF](recipes/migrate-from-cdktf.md)
  - [Switch between OpenTofu and Terraform](recipes/engines.md)
  - [Write in a language other than TypeScript](recipes/python.md)

## Appendix

- [`cdktf.json` keys](appendix/config.md)
- [Environment variables](appendix/env.md)
- [Names compared with CDKTF](appendix/cdktf-names.md)

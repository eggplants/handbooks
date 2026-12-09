# Summary

- [Introduction](README.md)

## Part 1: Getting started

- [Overview](intro/README.md)
  - [What `terraform` is](intro/what-is-terraform.md)
  - [Operating environment](intro/requirements.md)
  - [Installing `terraform`](intro/install.md)
- [Basic usage](basics/README.md)
  - [`terraform init`: initialize the working directory](basics/init.md)
  - [`terraform fmt` / `terraform validate`: format and check the configuration](basics/fmt-validate.md)
  - [`terraform plan`: preview the changes](basics/plan.md)
  - [`terraform apply`: apply the plan](basics/apply.md)
  - [`terraform destroy`: remove what you created](basics/destroy.md)

## Part 2: Writing configuration

- [Configuration file structure](config/README.md)
  - [Writing blocks and arguments](config/syntax.md)
- [Resources and data sources](resources/README.md)
  - [`resource`: declare what to manage](resources/resource.md)
  - [References and dependencies](resources/dependencies.md)
  - [`count` / `for_each`: create several of the same thing](resources/count-for-each.md)
  - [`lifecycle`: change how replacement and deletion behave](resources/lifecycle.md)
  - [`precondition` / `postcondition` / `check`: verify assumptions and results](resources/conditions.md)
  - [`data`: read existing information](resources/data.md)
- [Variables and outputs](values/README.md)
  - [`variable`: accept input](values/variable.md)
  - [Passing variable values and their precedence](values/passing.md)
  - [`validation` / `sensitive` / `nullable`: set conditions on input](values/validation.md)
  - [`locals` / `output`: name an expression, return a result](values/locals-output.md)
- [Expressions and functions](expr/README.md)
  - [Strings and templates](expr/strings.md)
  - [Conditional expressions, `for` expressions, splat expressions, and `dynamic` blocks](expr/loops.md)
  - [Functions](expr/functions.md)
  - [Type constraints and version constraints](expr/constraints.md)
- [Handling sensitive information](secrets/README.md)

## Part 3: Providers and modules

- [Providers](providers/README.md)
  - [`required_providers`: declare the providers you need](providers/requirements.md)
  - [The lock file and upgrades](providers/lock.md)
- [Modules](modules/README.md)
  - [`module`: package a configuration into reusable parts](modules/module.md)
  - [`source`: where a module comes from](modules/source.md)

## Part 4: State

- [State](state/README.md)
  - [The state file and `terraform state`](state/file.md)
  - [`backend`: change where state is stored](state/backend.md)
  - [Locking and `terraform force-unlock`](state/locking.md)
  - [`workspace`: separate state for the same configuration](state/workspace.md)
- [Restructuring state](refactor/README.md)
  - [`moved`: rename a resource](refactor/moved.md)
  - [`import`: bring an existing resource under management](refactor/import.md)
  - [`removed`: stop managing a resource](refactor/removed.md)
  - [`-replace`: replace a resource](refactor/replace.md)

## Part 5: Operations

- [Controlling plan and apply](run/README.md)
  - [`-out`: save a plan and apply it](run/plan-file.md)
  - [`-json`: machine-readable output](run/json.md)
- [`terraform test`: test a configuration](test/README.md)
- [`action`: actions and provisioners](actions/README.md)

## Part 6: Recipes

- [Inspect a plan with `jq` and stop CI](recipes/plan-guard.md)
- [Switch values per environment](recipes/environments.md)
- [Speed up `terraform init` with the plugin cache](recipes/plugin-cache.md)

## Appendix

- [Environment variables](appendix/env.md)
- [The CLI configuration file](appendix/cli-config.md)
- [Files in the working directory](appendix/files.md)

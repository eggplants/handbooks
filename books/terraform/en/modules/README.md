# Modules

As a configuration grows, you end up writing the same set of resources over and over. Things that are used together, such as network, server, and monitoring settings, can be grouped into a module. A module is a directory that holds `.tf` files. Like a function, it receives values through input variables and returns results through output values.

![The root module calls a child module with two module blocks. Each call passes input variable values and receives output values. The same module can be used twice with different values](../images/module-tree.svg)

The working directory in which you run `terraform` is called the **root module**. A module that the root module calls with a `module` block is called a **child module**. A child module can in turn call other child modules.

## The shape of a module

A module has no special syntax. Put ordinary `.tf` files, the same as in any configuration, in one directory, and that directory is a module. It is common to split the files by these names.

| File | What to write |
|---|---|
| `main.tf` | Resources and data sources |
| `variables.tf` | Input variables |
| `outputs.tf` | Output values |
| `versions.tf` | The `terraform` block (`required_version`, `required_providers`) |

File names are not fixed, and how you split them is for readability ([Configuration file structure](../config/README.md)).

## Why use a module

With a module, you can use the same configuration many times with different values. The resources inside a module are invisible to the caller, and the caller can use only the output values. Resource names are managed separately for each call, so resources with the same name can coexist in different calls. Users need to know only the input variables and output values, and if you change the inside without changing those, the users' configurations do not have to change.

Too many modules make a configuration harder to follow. For a single resource, making a module usually adds more work. Make a module when its set of input variables and output values has one coherent meaning.

# Overview

You want to build in production the same setup that worked in development. If you turn your clicks into a runbook and repeat it, forgetting a single setting is enough to make the two environments differ. To find out which one is right, you have to go through both environments item by item.

With Terraform, you write the shape of what you want in files. Terraform computes the difference from what actually exists and runs only the operations that close the gap. The files tell you how the environment should look. When you edit them and run Terraform again, only the part you changed is changed.

![The flow in which the shape written in configuration files is checked against the recorded state and the real infrastructure, and operations that close the differences are run](../images/overview.svg)

Each time it runs, the `terraform` command matches three things. The first is the desired shape written in the configuration files (`*.tf`). The second is the list of what the previous run created, recorded in the state file. The third is what actually exists now, confirmed by querying through the providers. From the differences among the three, it builds a list of operations to create, change, or delete (the plan). Once you approve the plan, it carries the operations out in dependency order and writes the result back to the state file.

You write and run a configuration for real in the next chapter, [Basic usage](../basics/README.md).

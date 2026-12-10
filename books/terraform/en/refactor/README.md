# Restructuring state

A configuration is not finished the moment you write it. You rename resources, move resources into modules, change `count` to `for_each`, bring resources made by hand under Terraform's management, or take them out of management. Each time you tidy up like this, the correspondence between the configuration and the state breaks.

For example, if you only rewrite a resource's name in the configuration, Terraform tries to delete the resource under the old name and create a resource under the new name. The real thing ends up being replaced. Use the mechanisms in this chapter when you want to change only the name on the state side, without changing the real thing.

## Going through a plan versus rewriting the state directly

State can be restructured in two ways.

| What you want to do | Through a plan | Rewrite the state directly |
|---|---|---|
| Change a name or location | `moved` block | `terraform state mv` |
| Bring in an existing resource | `import` block | `terraform import` |
| Stop managing | `removed` block | `terraform state rm` |
| Replace | `terraform apply -replace=ADDR` | `terraform taint` |

The commands in the right column rewrite the state on the spot. No plan is shown, so you cannot check what the rewrite does in a review.

The left column shows the restructuring in `plan`. You can check it and then apply it with `apply`. Of these, `moved`, `import`, and `removed` stay in the configuration as blocks. The same restructuring is applied to other states that use the same configuration (other workspaces or other environments) when `apply` runs on those states. If several states share one configuration, the block approach is the better fit. However, `import` tries to import the real thing with the same ID in the other states too, so when each state has a different real thing, do not put it in the shared configuration.

## Check with `plan` first

For any restructuring, first check with `plan` what will change and what will not. If the plan resulting from the restructuring is `0 to add, 0 to change, 0 to destroy`, nothing happens to the real things.

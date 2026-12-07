# Basic usage

Day-to-day work with `cdktn` is a loop: change the code, check the result, and apply. After you change the code, first run `cdktn synth` to see whether the Terraform configuration comes out as you intended. Then run `cdktn diff` to check the changes that Terraform or OpenTofu plans. If nothing looks wrong, apply with `cdktn deploy`. When you are done with what you created, clean it up with `cdktn destroy`.

![The loop of writing, synthesizing, checking the diff, and applying, with cleanup at the end.](../images/daily-loop.svg)

Let's go around this loop once with a project called `hello`, which only creates a file on your machine with the `local` provider. You need no cloud account. Even so, the flow of reading the plan with `diff` and approving it with `deploy` is the same as when you create cloud resources.

You create `hello` in `~/hello`. All the following examples run in this directory.

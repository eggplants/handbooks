# Synthesis

`cdktn synth` calls neither Terraform nor OpenTofu. It runs the command written in `app` in `cdktf.json`. When the application finally calls `app.synth()`, `App` converts the stacks that belong to it, one by one, into Terraform configuration and writes it to `cdktf.out/`. After that, `cdktn` reads the `manifest.json` that was written and shows which stacks were produced.

![`cdktf.out/` holds `manifest.json`, the catalog of the whole application, and one directory for each stack.](../images/cdktf-out.svg)

Inside `cdktf.out/`, there is a catalog for the whole application and a directory for each stack. `manifest.json` records the names and locations of the stacks and the stacks they depend on. The per-stack directory `stacks/<name>/` becomes the working directory when Terraform or OpenTofu runs, and it holds `cdk.tf.json`, `settings.tf.json`, and `settings.tofu.json`. When `cdktn diff` or `cdktn deploy` runs, `.terraform/`, `.terraform.lock.hcl`, and `plan` are added to this working directory as well. Files that resources create, such as those of `local_file`, can also end up here.

Synthesis does not call Terraform or OpenTofu. If the provider bindings are in place, it needs no cloud credentials and no network, and you can check whether the configuration is what you intended just by reading the output.

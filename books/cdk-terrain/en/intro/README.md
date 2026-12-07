# Overview

When Terraform configuration keeps repeating the same block, HCL's `for_each` and `dynamic` blocks can fold the repetition. But once conditions pile up, the expressions become hard to read.

CDK Terrain (`cdktn`) leaves the repetition and the conditions to a programming language you already use. Running an application written in TypeScript produces JSON that Terraform can read. As before, Terraform or OpenTofu is what actually changes the infrastructure.

![Code becomes Terraform JSON with `cdktn synth`, and Terraform or OpenTofu applies it.](../images/pipeline.svg)

As the figure shows, the work of `cdktn` has two stages. The stage that runs `main.ts` and writes JSON to `cdktf.out/` is called synthesis (synth), and it is what `cdktn synth` does. After that, `cdktn` calls Terraform or OpenTofu to run `init`, `plan`, and `apply`. `cdktn diff`, `cdktn deploy`, and `cdktn destroy` all synthesize first and then call the Terraform or OpenTofu command. With `--skip-synth`, they skip synthesis and use the configuration already in `cdktf.out/`.

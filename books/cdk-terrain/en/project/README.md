# Creating a project

Seen as a directory layout, what `cdktn init` creates falls into three roles: the application code (`main.ts`), the configuration that tells `cdktn` what to run and how (`cdktf.json`), and the generated output that `cdktn` writes (`cdktf.out/`, and `.gen/`, which holds the provider bindings). You write the first two. The generated output is covered by `.gitignore`.

![`cdktf.json` decides how `main.ts` runs. The result goes to `cdktf.out/`, and the provider bindings go to `.gen/`.](../images/project-layout.svg)

Every `cdktn` command starts by reading `cdktf.json` in the current directory. The `app` in `cdktf.json` is the command that runs the application. `cdktn synth` runs it, and the application writes the Terraform configuration to `cdktf.out/`. The `terraformProviders` and `terraformModules` you write in `cdktf.json` are the input when `cdktn get` generates code in `.gen/`.

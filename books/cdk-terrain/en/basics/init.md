# `cdktn init`: create a project

Running `cdktn init` in an empty directory creates a project skeleton that you can run right away. You specify the template with `--template` and tell it to keep state locally with `--local`, and you answer the remaining questions interactively.

```console
$ cd ~
$ mkdir hello
$ cd hello
$ cdktn init --template=typescript --local
✔ Which CLI will run this project? OpenTofu
Note: By supplying '--local' option you have chosen local storage mode for storing the state of your stack.
This means that your Terraform state file will be stored locally on disk in a file 'terraform.<STACK NAME>.tfstate' in the root of your project.
✔ Project Name hello
✔ Project Description My first CDKTN project
✔ Do you want to start from an existing Terraform project? No
✔ Do you want to send crash reports to the CDKTN team? Refer to
https://cdktn.io/docs/telemetry#crash-reporting for more information No
✔ Help us prioritize features and bolster regression tests: send anonymous usage telemetry (which
commands you run, your language, tooling versions and platform; never your code, paths or resource
names)? See https://cdktn.io/docs/telemetry No
Note: You can always add providers using 'cdktn provider add' later on
✔ What providers do you want to use?

added 2 packages in 443ms
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me

added 295 packages in 5s
npm warn install-scripts 2 packages have install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts   esbuild@0.28.2 (postinstall: node install.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
========================================================================================================

  Your CDKTN TypeScript project is ready!
...
```

In the example above, the answers were OpenTofu for `Which CLI will run this project?`, `n` for crash reports and usage telemetry, and no selection for the providers. `Project Name` and `Project Description` show the values that were typed.

The first `Note:` says that, because you passed `--local`, the state is saved in a file in the project directory. The `npm` lines are the output of `cdktn init` installing the template's dependencies with `npm install`.

## Options that skip the questions

If you pass the option that matches a question, the question is skipped.

| Question | Option |
|---|---|
| Template to use | `--template` (such as `typescript`) |
| Where to keep state (whether to use HCP Terraform) | `--local` (keep it locally) |
| `Project Name` / `Project Description` | `--project-name` / `--project-description` |
| `Which CLI will run this project?` | `--target` (`terraform`, `opentofu`, or `both`) |
| Crash reports / usage telemetry | `--enable-crash-reporting` / `--enable-usage-telemetry` |
| `What providers do you want to use?` | `--providers` (for example, `--providers local`) |
| `Do you want to start from an existing Terraform project?` | `--from-terraform-project` |

Five questions are asked only when standard input and standard output are a terminal and the environment variable `CI` is not set: `Which CLI will run this project?`, whether to start from an existing Terraform project, crash reports, usage telemetry, and the choice of providers. In CI or in a pipe, they are not asked, and the defaults apply. The template, the project name, and the description are asked whether or not you are on a terminal, and if standard input is closed, the command stops with the error `User force closed the prompt`. The same applies to the HCP Terraform question that you get when you omit `--local`. When you run it from a script, pass `--local`, `--template`, `--project-name`, and `--project-description`.

**When the questions are skipped, usage telemetry is enabled by default.** If you run `cdktn init` without `--enable-usage-telemetry` in an environment where the five questions above are skipped, it writes `"sendUsageTelemetry": "true"` to `cdktf.json`. Crash reports work the other way: they are not sent by default. You can switch both with values in `cdktf.json`, and you can also turn off usage telemetry with the environment variable `CHECKPOINT_DISABLE` ([`cdktf.json`: the project configuration file](../project/config.md)).

## Files that are created

```console
$ ls -A
.gitignore  AGENTS.md  cdktf.json  jest.config.js  node_modules       package.json  tsconfig.json
.mcp.json   __tests__  help        main.ts         package-lock.json  setup.js
```

| File | Contents |
|---|---|
| `main.ts` | The application itself. It defines stacks |
| `cdktf.json` | The project configuration |
| `package.json`, `package-lock.json` | npm dependencies. The `cdktn` library is included |
| `tsconfig.json`, `jest.config.js`, `setup.js`, `__tests__/` | TypeScript and test configuration |
| `help` | A list of the commands you use in the project. Read it with `cat help` |
| `AGENTS.md`, `.mcp.json` | A guide for AI agents, and the registration of the official documentation's MCP server |
| `.gitignore` | Excludes `cdktf.out`, `.gen`, `node_modules`, and so on |

`cdktn init` only writes `.mcp.json` and `AGENTS.md`. The `cdktn` command does not read them. If you do not use agents, you can delete them without affecting anything.

`main.ts` is an application that defines one empty stack.

```console
$ cat main.ts
import { Construct } from "constructs";
import { App, TerraformStack } from "cdktn";

class MyStack extends TerraformStack {
  constructor(scope: Construct, id: string) {
    super(scope, id);

    // define resources here
  }
}

const app = new App();
new MyStack(app, "hello");
app.synth();
```

`App` represents the whole `cdktn` application, and `MyStack`, which extends `TerraformStack`, corresponds to one Terraform configuration. The `"hello"` in `new MyStack(app, "hello")` is the name of the stack, and it is also the name of the output directory for `cdktn synth`. Calling `app.synth()` makes the application write the Terraform configuration. Stacks and constructs are explained in [Stacks and constructs](../code/constructs.md).

`cdktf.json` describes how `cdktn` runs this project.

```console
$ cat cdktf.json
{
  "$schema": "https://raw.githubusercontent.com/open-constructs/cdk-terrain/v0.25.1/cdktf.schema.json",
  "language": "typescript",
  "app": "npx tsx main.ts",
  "projectId": "3d15849a-2f65-4849-a121-bb87703b0b8a",
  "sendCrashReports": "false",
  "targetVersions": {
    "opentofu": ">=1.6.0"
  },
  "sendUsageTelemetry": "false",
  "terraformProviders": [],
  "terraformModules": [],
  "context": {
    "failOnConstructsOutsideOfStacks": "true",
    "canonicalAssetHashes": "true"
  }
}
```

`app` is the command that runs the application. `cdktn synth` runs this command to get the Terraform configuration. `targetVersions` lists only OpenTofu, because we passed `--target=opentofu`. The other keys are explained in [`cdktf.json`: the project configuration file](../project/config.md).

## Templates

The built-in templates you can pass to `--template` are `typescript`, `typescript-pnpm`, `python`, `python-pip`, `java`, `csharp`, and `go`: seven in all. [`--template`: choose a template](../project/template.md) explains how they differ.

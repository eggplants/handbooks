# `--template`: choose a template

The `--template` option of `cdktn init` chooses the project skeleton. You choose by the language you write the application in and the tool that manages its dependencies.

## Built-in templates

There are seven built-in templates.

| Template | `app` in `cdktf.json` | Dependency management |
|---|---|---|
| `typescript` | `npx tsx main.ts` | npm |
| `typescript-pnpm` | `pnpm exec tsx main.ts` | pnpm |
| `python` | `pipenv run python main.py` | Pipenv |
| `python-pip` | `python3 ./main.py` | pip (`requirements.txt`) |
| `java` | `./gradlew run` | Gradle |
| `csharp` | `dotnet run -p MyTerraformStack.csproj` | NuGet |
| `go` | `go run main.go` | Go modules |

`typescript-pnpm` requires pnpm 10.26 or later. Before it creates any files, `cdktn init` checks that the commands the template needs are on your PATH. For example, if you choose `python` and `pipenv` is missing, it prints `Unable to find "pipenv"` and exits.

If you omit `--template`, `cdktn init` lets you choose from a list. The list has `<remote zip file>` in addition to the seven built-in templates, and if you choose it, you can enter the URL of a zip file.

## `typescript-pnpm`: manage dependencies with `pnpm`

`typescript-pnpm` has the same contents as `typescript` but uses pnpm instead of npm to install dependencies. The following example also specifies the provider up front.

```console
$ cd ~
$ mkdir hello-pnpm
$ cd hello-pnpm
$ cdktn init --template=typescript-pnpm --local --project-name=hello-pnpm --project-description="pnpm project" --target=opentofu --enable-crash-reporting=false --enable-usage-telemetry=false --providers local --from-terraform-project=no
[2026-12-07T07:15:44.141] [INFO] default - Installing package @cdktn/provider-local @ 15.0.0 using pnpm.
[2026-12-07T07:15:45.295] [INFO] default - Package installed.
$ ls -A
.gitignore  AGENTS.md  cdktf.json  jest.config.js  node_modules  pnpm-lock.yaml       setup.js
.mcp.json   __tests__  help        main.ts         package.json  pnpm-workspace.yaml  tsconfig.json
```

The `app` in `cdktf.json` becomes `pnpm exec tsx main.ts`, and `package.json` records the pnpm version that was used in `packageManager`.

```console
$ grep -E '"app"|"packageManager"' cdktf.json package.json
cdktf.json:  "app": "pnpm exec tsx main.ts",
package.json:  "packageManager": "pnpm@12.16.1"
```

`pnpm-workspace.yaml` is the file that holds the permissions, because pnpm 10 and later require permission before it runs the build scripts of dependency packages.

```console
$ cat pnpm-workspace.yaml
allowBuilds:
  esbuild: true
  unrs-resolver: true
  "@parcel/watcher": false
```

## Pass your own template as a zip URL

If you pass a URL to `--template`, `cdktn init` downloads the zip file from that URL and unpacks it. The directory in the zip file where it finds `cdktf.json` is used as the template. You can use this to distribute your organization's project skeleton.

A template consists of three things: `cdktf.json`, the application, and `.hooks.sscaff.js`. First write `cdktf.json`.

```json
{
  "language": "typescript",
  "app": "npx tsx main.ts",
  "projectId": "{{ projectId }}",
  "terraformProviders": [],
  "terraformModules": [],
  "context": {}
}
```

Write the application's `main.ts` too.

```ts
import { App, TerraformStack } from "cdktn";

const app = new App();
new TerraformStack(app, "{{ $base }}");
app.synth();
```

Each `{{ variable name }}` in the files is replaced with a value when `cdktn init` expands the template. `$base` is the name of the directory where you ran `cdktn init`, and `projectId` is a newly generated UUID.

The main variables that `cdktn init` passes to the template are as follows.

| Variable | Contents |
|---|---|
| `$base` | The name of the project directory |
| `Name`, `Description` | The values of `--project-name` and `--project-description` |
| `projectId` | The UUID of the new project |
| `packageManager`, `pmRun`, `pmAdd`, `pmExec` | The name of the dependency tool and its commands for running, adding, and one-off execution |
| `npm_cdktf`, `pypi_cdktf` | How the `cdktn` library is specified on npm and PyPI (such as `cdktn@^0.25.1`) |
| `sendCrashReports`, `sendUsageTelemetry` | The settings for crash reports and usage telemetry |

Write the work that happens before and after the expansion, such as installing dependencies, in `.hooks.sscaff.js`. `pre` runs before the files are expanded, and `post` runs after.

```js
const { execSync } = require("child_process");

exports.post = (ctx) => {
  console.log(`Created ${ctx.Name}`);
  execSync("npm install cdktn constructs tsx", {
    stdio: "inherit",
    env: { ...process.env, NODE_ENV: "development" },
  });
};
```

`ctx` holds the variables in the table above. Pack the template into a zip file and serve it over HTTP. Here we serve it from your machine with `python3 -m http.server`.

```console
$ cd ~
$ zip -qr starter.zip starter
$ unzip -l starter.zip
        0  2026-12-07 07:15   starter/
      251  2026-12-07 07:15   starter/.hooks.sscaff.js
      122  2026-12-07 07:15   starter/main.ts
      164  2026-12-07 07:15   starter/cdktf.json
---------                     -------
      537                     4 files
```

Pass the URL to `cdktn init`.

```console
$ cd ~
$ mkdir from-zip
$ cd from-zip
$ cdktn init --template=http://localhost:8000/starter.zip --local --project-name=from-zip --project-description="from a zip" --target=opentofu --enable-crash-reporting=false --enable-usage-telemetry=false --from-terraform-project=no
Note: By supplying '--local' option you have chosen local storage mode for storing the state of your stack.
This means that your Terraform state file will be stored locally on disk in a file 'terraform.<STACK NAME>.tfstate' in the root of your project.
Fetching remote template from: http://localhost:8000/starter.zip
Downloading "starter.zip" to temporary directory
Extracting zip file
Looking for directory containing cdktf.json
Note: You can always add providers using 'cdktn provider add' later on
✔ What providers do you want to use?
Created from-zip

added 5 packages in 556ms
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   esbuild@0.28.2 (postinstall: node install.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
Clearing up temporary directory of remote template
$ ls -A
cdktf.json  main.ts  node_modules  package-lock.json  package.json
```

The `{{ $base }}` in the template's `main.ts` was replaced with the directory name `from-zip`.

```console
$ cat main.ts
import { App, TerraformStack } from "cdktn";

const app = new App();
new TerraformStack(app, "from-zip");
app.synth();
```

For a template without `.hooks.sscaff.js`, `cdktn init` installs no dependencies. All the necessary work has to be written on the template side.

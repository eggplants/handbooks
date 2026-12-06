# `--template`: テンプレートを選ぶ

`cdktn init` の `--template` はプロジェクトの雛形を選ぶ。選ぶ基準はアプリケーションを書く言語と、依存の管理に使うツールである。

## 組み込みのテンプレート

組み込みのテンプレートは七つある。

| テンプレート | `cdktf.json` の `app` | 依存の管理 |
|---|---|---|
| `typescript` | `npx tsx main.ts` | npm |
| `typescript-pnpm` | `pnpm exec tsx main.ts` | pnpm |
| `python` | `pipenv run python main.py` | Pipenv |
| `python-pip` | `python3 ./main.py` | pip（`requirements.txt`） |
| `java` | `./gradlew run` | Gradle |
| `csharp` | `dotnet run -p MyTerraformStack.csproj` | NuGet |
| `go` | `go run main.go` | Go のモジュール |

`typescript-pnpm` は pnpm 10.26 以降を必要とする。`cdktn init` は、テンプレートに必要なコマンドが PATH にあるかを、ファイルを作る前に確かめる。例えば `python` を選んで `pipenv` が無ければ、`Unable to find "pipenv"` と表示して終わる。

`--template` を省くと、`cdktn init` は一覧から選ばせる。一覧には、組み込みの七つに加えて `<remote zip file>` があり、これを選ぶと zip の URL を入力できる。

## `typescript-pnpm`: `pnpm` で依存を管理する

`typescript-pnpm` は `typescript` と同じ内容で、依存のインストールに npm ではなく pnpm を使う。次の例ではプロバイダーも最初に指定している。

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

`cdktf.json` の `app` が `pnpm exec tsx main.ts` になり、`package.json` には使った pnpm のバージョンが `packageManager` に書かれる。

```console
$ grep -E '"app"|"packageManager"' cdktf.json package.json
cdktf.json:  "app": "pnpm exec tsx main.ts",
package.json:  "packageManager": "pnpm@12.16.1"
```

`pnpm-workspace.yaml` は、pnpm 10 以降が依存パッケージのビルドスクリプトの実行を許可制にしているので、その許可を書いたファイルである。

```console
$ cat pnpm-workspace.yaml
allowBuilds:
  esbuild: true
  unrs-resolver: true
  "@parcel/watcher": false
```

## 自作のテンプレートを zip の URL で渡す

`--template` に URL を渡すと、`cdktn init` はその URL から zip をダウンロードして展開する。zip の中で `cdktf.json` が見つかったディレクトリが、テンプレートとして使われる。組織のプロジェクトの雛形を配るときに使う。

テンプレートは `cdktf.json`、アプリケーション、`.hooks.sscaff.js` の三つでできる。まず `cdktf.json` を書く。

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

アプリケーションの `main.ts` も書く。

```ts
import { App, TerraformStack } from "cdktn";

const app = new App();
new TerraformStack(app, "{{ $base }}");
app.synth();
```

ファイルの中の `{{ 変数名 }}` は、`cdktn init` がテンプレートを展開するときに値へ置き換わる。`$base` は、`cdktn init` を実行したディレクトリの名前、`projectId` は新しく作った UUID である。

`cdktn init` がテンプレートに渡す主な変数は、次のとおりである。

| 変数 | 内容 |
|---|---|
| `$base` | プロジェクトのディレクトリの名前 |
| `Name`、`Description` | `--project-name`、`--project-description` の値 |
| `projectId` | 新しく作られるプロジェクトの UUID |
| `packageManager`、`pmRun`、`pmAdd`、`pmExec` | 依存を管理するツールの名前と、実行、追加、一時実行のコマンド |
| `npm_cdktf`、`pypi_cdktf` | `cdktn` ライブラリの npm と PyPI での指定（`cdktn@^0.25.1` など） |
| `sendCrashReports`、`sendUsageTelemetry` | クラッシュ報告と使用状況のテレメトリの設定 |

依存のインストールのような、展開の前後の処理は `.hooks.sscaff.js` に書く。`pre` はファイルを展開する前に、`post` は展開した後に呼ばれる。

```js
const { execSync } = require("child_process");

exports.post = (ctx) => {
  console.log(`${ctx.Name} を作った`);
  execSync("npm install cdktn constructs tsx", {
    stdio: "inherit",
    env: { ...process.env, NODE_ENV: "development" },
  });
};
```

`ctx` には、上の表の変数が入っている。zip にまとめて、HTTP で配る。ここでは `python3 -m http.server` で、手元から配信する。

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

`cdktn init` に URL を渡す。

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
from-zip を作った

added 5 packages in 556ms
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   esbuild@0.28.2 (postinstall: node install.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
Clearing up temporary directory of remote template
$ ls -A
cdktf.json  main.ts  node_modules  package-lock.json  package.json
```

テンプレートの `main.ts` にあった `{{ $base }}` はディレクトリの名前の `from-zip` に置き換わっている。

```console
$ cat main.ts
import { App, TerraformStack } from "cdktn";

const app = new App();
new TerraformStack(app, "from-zip");
app.synth();
```

`.hooks.sscaff.js` を持たないテンプレートでは、`cdktn init` は依存のインストールをしない。必要な処理はすべてテンプレートの側に書く。

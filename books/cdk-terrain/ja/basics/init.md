# `cdktn init`: プロジェクトを作る

空のディレクトリで `cdktn init` を実行すると、動かせるプロジェクトの雛形ができる。`--template` でテンプレートを、`--local` で状態をローカルに置くことを指定すると、残りは質問に答えて決める。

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

上の例では `Which CLI will run this project?` に OpenTofu を、クラッシュ報告と使用状況のテレメトリには `n` を、プロバイダーの選択は何も選ばずに答えた。`Project Name` と `Project Description` は入力した値が表示されている。

最初の `Note:` は、`--local` を付けたので、状態（state）がプロジェクトのディレクトリのファイルに保存される、という通知である。`npm` の行は、`cdktn init` がテンプレートの依存を `npm install` で入れた出力である。

## 質問を省くオプション

質問に対応するオプションを渡すと、質問は省かれる。

| 質問 | オプション |
|---|---|
| 使うテンプレート | `--template`（`typescript` など） |
| 状態の置き場所（HCP Terraform を使うか） | `--local`（ローカルに置く） |
| `Project Name` / `Project Description` | `--project-name` / `--project-description` |
| `Which CLI will run this project?` | `--target`（`terraform`、`opentofu`、`both`） |
| クラッシュ報告 / 使用状況のテレメトリ | `--enable-crash-reporting` / `--enable-usage-telemetry` |
| `What providers do you want to use?` | `--providers`（例: `--providers local`） |
| `Do you want to start from an existing Terraform project?` | `--from-terraform-project` |

標準入力と標準出力が端末で、環境変数 `CI` が設定されていないときに限り聞かれる質問がある。`Which CLI will run this project?`、既存の Terraform プロジェクトから始めるか、クラッシュ報告、使用状況のテレメトリ、プロバイダーの選択の五つである。CI やパイプの中で実行すると、これらは聞かれずに既定値になる。テンプレート、プロジェクトの名前と説明は、端末かどうかに関わらず聞かれ、標準入力が閉じていると `User force closed the prompt` というエラーで止まる。`--local` を付けないときの HCP Terraform の質問も同じである。スクリプトから実行するときは、`--local`、`--template`、`--project-name`、`--project-description` を渡す。

**質問されない環境で実行すると、使用状況のテレメトリは既定で有効になる。** `--enable-usage-telemetry` を渡さずに、上の五つの質問が省かれる環境で `cdktn init` を実行すると、`cdktf.json` に `"sendUsageTelemetry": "true"` が書かれる。クラッシュ報告は逆で、既定では送られない。どちらも `cdktf.json` の値で切り替えられ、使用状況のテレメトリは環境変数 `CHECKPOINT_DISABLE` でも止められる（[「`cdktf.json`: プロジェクトの設定ファイル」](../project/config.md)）。

## 作られるファイル

```console
$ ls -A
.gitignore  AGENTS.md  cdktf.json  jest.config.js  node_modules       package.json  tsconfig.json
.mcp.json   __tests__  help        main.ts         package-lock.json  setup.js
```

| ファイル | 内容 |
|---|---|
| `main.ts` | アプリケーションの本体。スタックを定義する |
| `cdktf.json` | プロジェクトの設定 |
| `package.json`、`package-lock.json` | npm の依存。`cdktn` ライブラリが入っている |
| `tsconfig.json`、`jest.config.js`、`setup.js`、`__tests__/` | TypeScript とテストの設定 |
| `help` | プロジェクトで使うコマンドの一覧。`cat help` で読める |
| `AGENTS.md`、`.mcp.json` | AI エージェント向けの案内と、公式ドキュメントの MCP サーバーの登録 |
| `.gitignore` | `cdktf.out`、`.gen`、`node_modules` などを除外する |

`.mcp.json` と `AGENTS.md` は `cdktn init` が書くだけで、`cdktn` コマンドは読まない。エージェントを使わないなら、削除しても動作に影響しない。

`main.ts` は、空のスタックを一つ定義したアプリケーションである。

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

`App` が `cdktn` のアプリケーション全体を表し、`TerraformStack` を継承した `MyStack` が一つの Terraform の設定に対応する。`new MyStack(app, "hello")` の `"hello"` がスタックの名前で、`cdktn synth` の出力先のディレクトリ名にもなる。`app.synth()` を呼ぶと、アプリケーションが Terraform の設定を書き出す。スタックとコンストラクトの詳細は[「スタックとコンストラクト」](../code/constructs.md)で説明する。

`cdktf.json` には、このプロジェクトを `cdktn` がどう動かすかが書かれている。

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

`app` が、アプリケーションを実行するコマンドである。`cdktn synth` は、このコマンドを実行して Terraform の設定を得る。`targetVersions` には、`--target=opentofu` を渡したので OpenTofu だけが書かれている。ほかのキーは[「`cdktf.json`: プロジェクトの設定ファイル」](../project/config.md)で説明する。

## テンプレート

`--template` に渡せる組み込みのテンプレートは `typescript`、`typescript-pnpm`、`python`、`python-pip`、`java`、`csharp`、`go` の七つである。それぞれの違いは[「`--template`: テンプレートを選ぶ」](../project/template.md)で説明する。

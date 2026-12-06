# テスト

インフラのコードを、反映して確かめるのは、手間も時間もかかり、失敗すると本物のリソースに影響する。`cdktn` のアプリケーションは合成の結果（JSON）を検査できるので、反映の前に、設定が意図どおりかを、ふつうのテストで確かめられる。`cdktn` は `Testing` クラスと、jest のマッチャーを用意している。本書では jest を使う。

## テストの準備

`cdktn init` の TypeScript のテンプレートは、`jest.config.js`、`setup.js`、`__tests__/` をそろえている。ところが、`cdktn provider add` は `devDependencies` を消す（[「`cdktn provider add`: プロバイダーを足す」](../providers/add.md)）。`npm test` が `jest: not found` で失敗したら、`npm install` で戻す。

```console
$ npm install
added 295 packages in 2s
```

## テストする対象

テストしやすいように、スタックを、アプリケーションから切り離して、クラスとして書く。環境の一覧を受け取って、環境ごとに `File` を作るスタックを例にする。

```ts
import { Construct } from "constructs";
import { TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

export interface ConfigStackProps {
  readonly environments: string[];
}

export class ConfigStack extends TerraformStack {
  constructor(scope: Construct, id: string, props: ConfigStackProps) {
    super(scope, id);
    new LocalProvider(this, "local");
    props.environments.forEach((env) => {
      new File(this, `config-${env}`, {
        filename: `${env}.conf`,
        content: `env=${env}\n`,
      });
    });
  }
}
```

## リソースを検査する

`Testing.app()` でテスト用の `App` を作り、スタックを作って、`Testing.synth(stack)` で合成する。合成の結果は JSON の文字列で、`toHaveResource` と `toHaveResourceWithProperties` で検査する。

```ts
import "cdktn/lib/testing/adapters/jest";
import { Testing } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { ConfigStack } from "../lib-stack";

describe("ConfigStack", () => {
  it("環境ごとに File を作る", () => {
    const app = Testing.app();
    const stack = new ConfigStack(app, "test", {
      environments: ["dev", "prod"],
    });
    const synthesized = Testing.synth(stack);

    expect(synthesized).toHaveResource(File);
    expect(synthesized).toHaveResourceWithProperties(File, {
      filename: "prod.conf",
      content: "env=prod\n",
    });
  });

  it("スナップショットと一致する", () => {
    const app = Testing.app();
    const stack = new ConfigStack(app, "snap", { environments: ["dev"] });
    expect(Testing.synth(stack)).toMatchSnapshot();
  });

  it("Terraform として有効", () => {
    const app = Testing.app();
    const stack = new ConfigStack(app, "valid", { environments: ["dev"] });
    expect(Testing.fullSynth(stack)).toBeValidTerraform();
  });
});
```

```console
$ npm test
 PASS  __tests__/config-stack-test.ts
 › 1 snapshot written.
 PASS  __tests__/main-test.ts

Snapshot Summary
 › 1 snapshot written from 1 test suite.

Test Suites: 2 passed, 2 total
Tests:       1 todo, 3 passed, 4 total
Snapshots:   1 written, 1 total
Time:        1.098 s
Ran all test suites.
```

三つのテストは、検査の強さが違う。

| 検査 | 内容 |
|---|---|
| `toHaveResource`、`toHaveResourceWithProperties` | 指定したクラスのリソースが、指定した属性を持つかを調べる。データソースとプロバイダーには、`toHaveDataSource`、`toHaveProvider` と、`...WithProperties` がある |
| `toMatchSnapshot` | 合成した JSON 全体を、保存済みのスナップショットと比べる。初回は書き込み、以降は差分があると失敗する |
| `toBeValidTerraform` | `Testing.fullSynth` で実際にファイルを書き出し、Terraform か OpenTofu の `validate` を実行する |

`toPlanSuccessfully` は、同じ書き出しに対して `plan` まで実行する。`toBeValidTerraform` と `toPlanSuccessfully` は `terraform` などのコマンドを呼び、プロバイダーをダウンロードするので、ネットワークが要り、時間もかかる。

`toBeValidTerraform` と `toPlanSuccessfully` が呼ぶコマンドは、`cdktn` のコマンドと同じ順で決まる。環境変数 `TERRAFORM_BINARY_NAME` があればそれを、なければ、`cdktf.json` の `targetVersions` に OpenTofu だけが書かれているときは `tofu` を、それ以外は `terraform` を呼ぶ。このページの例は `--target=opentofu` で作ったプロジェクトなので、`tofu` が呼ばれる。

## `Testing.app()` の既定値

`Testing.synth` は、`cdktn` を通さずに、メモリの中で合成する。そのため、`cdktf.json` は読まれない。`Testing.app()` は、`cdktn init` が `context` に書く二つのフラグ（`failOnConstructsOutsideOfStacks` と `canonicalAssetHashes`）を、既定で有効にしている。`cdktn` のバージョンは `stubbed` に固定される。`cdktf.json` の `context` に自分で足した値を使うアプリケーションは、`Testing.app({ context: { ... } })` で値を渡す。

# `cdktn` とはなにか

`cdktn` は、TypeScript や Python で書いたコードから Terraform と OpenTofu の設定を生成し、反映するところまでを行うコマンドラインツールである。製品名は CDK Terrain（略称は CDKTN）で、コマンドとライブラリの名前が `cdktn` になる。

## CDKTF を引き継いだプロジェクト

HashiCorp が開発していた CDK for Terraform（CDKTF）は非推奨になり、リポジトリの `hashicorp/terraform-cdk` はアーカイブされた。CDKTN はそのコードとコミット履歴を、コミュニティが引き継いだフォークである。開発は [Open Construct Foundation](https://the-ocf.org) のもとで、[`open-constructs/cdk-terrain`](https://github.com/open-constructs/cdk-terrain) で進んでいる。ライセンスは CDKTF と同じ MPL-2.0 である。

最初のリリースである 0.22.0 で、パッケージ名が変わった。

| CDKTF | CDKTN |
|---|---|
| `cdktf` | `cdktn` |
| `cdktf-cli` | `cdktn-cli` |
| `@cdktf/*` | `@cdktn/*` |

一方で、設定ファイル `cdktf.json`、環境変数の `CDKTF_` 接頭辞、リソースの論理 ID は CDKTF のままである。名前を引き継いだ部分が残っているので、本書にも `cdktn` のコマンドが `cdktf.json` を読む場面が出てくる。CDKTF のプロジェクトを移すときの手順は[「CDKTF から移行する」](../recipes/migrate-from-cdktf.md)にまとめた。

## 二つのパッケージ

CDKTN は二つの npm パッケージでできている。

- `cdktn-cli`: `cdktn` コマンド。プロジェクトの作成、合成、反映を行う。
- `cdktn`: アプリケーションから使うライブラリ。スタックやリソースを表すクラスを持つ。

どちらも TypeScript で書かれている。ライブラリは jsii で Python、Java、C#、Go のパッケージにも変換されて配布されるので、同じクラスをそれぞれの言語から使える。

## コードが Terraform の設定になる

三つの環境ぶんの設定ファイルを作るアプリケーションで、考え方を見よう。次の `main.ts` は環境の名前の配列を `forEach` で回し、`local_file` リソースを三つ作る。`prod` だけレプリカの数を 3 にしている。

```ts
import { Construct } from "constructs";
import { App, TerraformStack } from "cdktn";
import { File } from "@cdktn/provider-local/lib/file";
import { LocalProvider } from "@cdktn/provider-local/lib/provider";

class SampleStack extends TerraformStack {
  constructor(scope: Construct, id: string) {
    super(scope, id);

    new LocalProvider(this, "local");

    ["dev", "staging", "prod"].forEach((env) => {
      new File(this, `config-${env}`, {
        filename: `${env}.conf`,
        content: `env=${env}\nreplicas=${env === "prod" ? 3 : 1}\n`,
      });
    });
  }
}

const app = new App();
new SampleStack(app, "sample");
app.synth();
```

`cdktn synth` を実行すると、`cdktf.out/` の下に Terraform の設定が JSON で出力される。`local_file` リソースの部分だけを `jq` で取り出す。

```console
$ cdktn synth

⠸ Synthesizing
[2026-12-07T07:14:56.015] [ERROR] default - npm warn exec The following package was not found and will be installed: tsx@4.23.15
Generated Terraform code for the stacks: sample
$ jq '.resource.local_file | map_values({filename, content})' cdktf.out/stacks/sample/cdk.tf.json
{
  "config-dev": {
    "filename": "dev.conf",
    "content": "env=dev\nreplicas=1\n"
  },
  "config-prod": {
    "filename": "prod.conf",
    "content": "env=prod\nreplicas=3\n"
  },
  "config-staging": {
    "filename": "staging.conf",
    "content": "env=staging\nreplicas=1\n"
  }
}
```

`[ERROR]` で始まる行は、`npx` が `tsx` を取得したときの警告である。`cdktn` は、アプリケーションが標準エラー出力に出した行を、すべて `[ERROR]` として表示する。

ループも条件式も TypeScript の文法で書いたものが、`local_file` が三つ並んだ設定になった。この JSON は Terraform と OpenTofu がそのまま読める。リソースを実際に作るのは、Terraform か OpenTofu である。そのため、プロバイダーも状態の管理も Terraform のエコシステムをそのまま使える。

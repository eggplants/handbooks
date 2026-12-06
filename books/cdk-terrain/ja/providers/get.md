# `cdktn get`: バインディングを生成する

`cdktn get` は、`cdktf.json` の `terraformProviders` と `terraformModules` に書かれたプロバイダーとモジュールのスキーマを取得して、アプリケーションから使うクラスを `.gen/` に生成する。`cdktn provider add` がローカルのプロバイダーを足すときは、この `cdktn get` を自動で実行する。自分で実行するのは、次のような場合である。

- `cdktf.json` を手で書き換えて、プロバイダーやモジュールを足したり、バージョンの制約を変えたとき
- Git からクローンしたばかりで、`.gen/` がないとき
- `cdktn` のバージョンを上げて、バインディングを作り直したいとき

## `.gen/` の中身

```console
$ cd ~/providers-demo
$ cdktn get

Generated typescript constructs in the output directory: .gen
$ ls -A .gen
constraints.json  providers  versions.json
$ cat .gen/constraints.json
{
  "cdktf": "0.25.1",
  "providers": {
    "archive": "~> 2.8",
    "time": "~>0.12"
  },
  "targetVersions": {
    "opentofu": ">=1.6.0"
  },
  "cli": {
    "name": "opentofu",
    "version": "1.13.10"
  }
}
```

プロバイダーのクラスは `.gen/providers/<名前>/`、モジュールのクラスは `.gen/modules/` の下に置かれる。`constraints.json` には、生成に使った `cdktn` のバージョン、プロバイダーの制約、`targetVersions`、呼び出した CLI が記録される。`versions.json` には、生成したプロバイダーのバージョンが入っている。

```console
$ cat .gen/versions.json
{
  "registry.opentofu.org/hashicorp/archive": "2.8.1",
  "registry.opentofu.org/hashicorp/time": "0.14.2"
}
```

## `.gen/` がないと合成できない

`cdktf.json` にプロバイダーやモジュールが書かれているプロジェクトで `.gen/` がないと、`cdktn synth` は、アプリケーションを実行する前に止まる。

```console
$ mv .gen .gen-away
$ cdktn synth
Usage Error: synthesis failed, run "cdktn get" to generate providers in .gen
```

`cdktn get` で作り直せば、合成できる。

```console
$ cdktn get

Generated typescript constructs in the output directory: .gen
$ cdktn synth

Generated Terraform code for the stacks: providers-demo
```

`cdktn init` が作る `.gitignore` は `.gen` を除外している。一方、同じく `cdktn init` が作る `help` には「`.gen/` をチェックインするとよい」と書かれている。どちらにするかはプロジェクトで決めることだが、除外したままなら、CI やクローンした先で `cdktn synth` の前に `cdktn get` を実行する。

## オプション

| オプション | 内容 |
|---|---|
| `-o`、`--output` | バインディングの出力先。`cdktf.json` の `codeMakerOutput`、なければ `.gen` |
| `-l`、`--language` | 生成する言語。`cdktf.json` の `language` が既定 |
| `--force` | すべてのコンストラクトを生成し直す |
| `--parallelism` | 同時に生成するプロバイダーとモジュールの数。TypeScript 以外の言語にだけ意味がある。既定は無制限（`-1`） |
| `--show-performance-info` | 実行時間とメモリの使用量を表示する |

`--show-performance-info` を付けると、終わりに実行時間とメモリの情報が出る。

```console
$ cdktn get --show-performance-info
[2026-12-07T07:17:26.546] [INFO] default - Command took 0.21s with NaNGb of memory on average and -InfinityGb of memory at peak
```

本書を書いたときの環境では、メモリの値が `NaNGb` と `-InfinityGb` になった。実行時間は読み取れる。

## モジュールのバインディング

`terraformModules` にはローカルのディレクトリのモジュールと、レジストリのモジュールを書ける。ローカルのモジュールは `./` か `../` で始まるパスで指定する。レジストリのモジュールは `名前空間/名前/プロバイダー@バージョン制約` の形である。

```hcl
variable "name" {
  type = string
}

resource "terraform_data" "greeting" {
  input = "Hello, ${var.name}!"
}

output "message" {
  value = terraform_data.greeting.output
}
```

```console
$ jq '.terraformModules = ["./modules/greeting", "hashicorp/dir/template@~> 1.0"]' cdktf.json > cdktf.json.new && mv cdktf.json.new cdktf.json
$ cdktn get

Generated typescript constructs in the output directory: .gen
$ find .gen/modules -type f
.gen/modules/hashicorp/template/dir.ts
.gen/modules/modules/greeting.ts
```

`Greeting` と `Dir` のクラスが `.gen/modules/` の下にできた。生成したクラスの中身は、モジュールの `variable` が設定の項目に、`output` が `...Output` で終わるプロパティになる。

```console
$ sed -n '/^export interface/,/^}/p;/^export class/,/^  public constructor/p' .gen/modules/modules/greeting.ts
export interface GreetingConfig extends TerraformModuleUserConfig {
  /**
  */
  readonly name: string;
}
export class Greeting extends TerraformModule {
  private readonly inputs: { [name: string]: any } = { };
  public constructor(scope: Construct, id: string, config: GreetingConfig) {
```

モジュールのクラスの使い方は[「モジュール」](../code/modules.md)で説明する。

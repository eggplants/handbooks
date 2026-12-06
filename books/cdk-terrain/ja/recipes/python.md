# TypeScript 以外の言語で書く

`cdktn` のライブラリは jsii で、Python、Java、C#、Go にも配布されている。コマンドとプロジェクトの構成は TypeScript と同じで、違うのは、アプリケーションの言語、依存を入れるツール、`cdktn get` の翻訳の手順、命名規則である。ここでは Python で、`cdktn init` から `cdktn synth` までを動かす。

## Python のプロジェクトを作る

Python のテンプレートには依存を pip で管理する `python-pip` と、Pipenv で管理する `python` がある。ここでは `python-pip` を使う。`cdktn` は、`pip3` が PATH にあることを前提にするので、先に仮想環境を作って有効にする。

```console
$ python3 -m venv .venv
$ source .venv/bin/activate
```

```console
$ cd ~
$ mkdir hello-py
$ cd hello-py
$ cdktn init --template=python-pip --local --project-name=hello-py --project-description="Python project" --target=opentofu --enable-crash-reporting=false --enable-usage-telemetry=false --from-terraform-project=no
Note: By supplying '--local' option you have chosen local storage mode for storing the state of your stack.
Note: You can always add providers using 'cdktn provider add' later on
✔ What providers do you want to use?
  Your cdktn Python project is ready!
$ ls -A
.gitignore  .mcp.json  AGENTS.md  cdktf.json  help  main-test.py  main.py  requirements.txt
$ cat requirements.txt
cdktn~=0.25.1
pytest
```

`cdktn init` は、`requirements.txt` に書いた依存を `pip3 install` で入れた。`cdktf.json` の `app` は `python3 ./main.py` である。

```console
$ jq -r .app cdktf.json
python3 ./main.py
$ cat main.py
#!/usr/bin/env python
from constructs import Construct
from cdktn import App, TerraformStack


class MyStack(TerraformStack):
    def __init__(self, scope: Construct, id: str):
        super().__init__(scope, id)

        # define resources here


app = App()
MyStack(app, "hello-py")

app.synth()
```

ライブラリのクラスは TypeScript と同じ構造のまま、Python の命名規則に変わる。コンストラクターは `scope` と `id` を位置引数で受け取り、設定の項目はキーワード引数になる。設定の項目名は `snake_case` である。

## プロバイダーを足して合成する

`cdktn provider add` は、Python では PyPI のビルド済みのパッケージを `requirements.txt` に足して、`pip3 install` で入れる。

```console
$ cdktn provider add local
Package installed.
$ cat requirements.txt
cdktn~=0.25.1
pytest

cdktn-provider-local~=15.0.0
```

プロバイダーのパッケージは `cdktn_provider_local` というモジュールで読み込む。`main.py` を書き換える。

```python
#!/usr/bin/env python
from constructs import Construct
from cdktn import App, TerraformStack
from cdktn_provider_local.file import File
from cdktn_provider_local.provider import LocalProvider


class MyStack(TerraformStack):
    def __init__(self, scope: Construct, id: str):
        super().__init__(scope, id)

        LocalProvider(self, "local")
        File(
            self,
            "greeting",
            filename="greeting.txt",
            content="Hello from Python!\n",
        )


app = App()
MyStack(app, "hello-py")

app.synth()
```

```console
$ cdktn synth

Generated Terraform code for the stacks: hello-py
$ jq .resource cdktf.out/stacks/hello-py/cdk.tf.json
{
  "local_file": {
    "greeting": {
      "//": {
        "metadata": {
          "path": "hello-py/greeting",
          "uniqueId": "greeting"
        }
      },
      "content": "Hello from Python!\n",
      "filename": "greeting.txt"
    }
  }
}
```

合成した JSON は TypeScript の例と同じ形である。ここから先の `cdktn diff`、`cdktn deploy`、`cdktn destroy` も、言語に関係なく同じように使える。

## 言語ごとの前提

Java、C#、Go のテンプレートも `cdktn init` にある。本書ではそれらを動かしていない。必要になるものはテンプレートごとに決まっている（[「`--template`: テンプレートを選ぶ」](../project/template.md)）。

TypeScript の `cdktn get` が生成するコードは、TypeScript のままで、`.gen/` に置かれる。TypeScript 以外の言語では、`jsii` で各言語に翻訳する手順が加わるので、`cdktn get` に時間がかかる。`--parallelism` は、この翻訳を同時にいくつ行うかを決める。

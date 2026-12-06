# Write in a language other than TypeScript

The `cdktn` library is also distributed for Python, Java, C#, and Go through jsii. The commands and the project layout are the same as for TypeScript. What differs is the language of the application, the tool that installs dependencies, the translation step of `cdktn get`, and the naming conventions. Here we run Python from `cdktn init` through `cdktn synth`.

## Create a Python project

The Python templates are `python-pip`, which manages dependencies with pip, and `python`, which manages them with Pipenv. Here we use `python-pip`. `cdktn` assumes that `pip3` is on your PATH, so create and activate a virtual environment first.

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

`cdktn init` installed the dependencies listed in `requirements.txt` with `pip3 install`. The `app` in `cdktf.json` is `python3 ./main.py`.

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

The library classes keep the same structure as in TypeScript but follow Python's naming conventions. The constructor takes `scope` and `id` as positional arguments, and the items of the config become keyword arguments. The setting names are in `snake_case`.

## Add a provider and synthesize

In Python, `cdktn provider add` adds the prebuilt package from PyPI to `requirements.txt` and installs it with `pip3 install`.

```console
$ cdktn provider add local
Package installed.
$ cat requirements.txt
cdktn~=0.25.1
pytest

cdktn-provider-local~=15.0.0
```

You import the provider package as the module `cdktn_provider_local`. Rewrite `main.py`.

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

The synthesized JSON has the same shape as in the TypeScript example. From here on, `cdktn diff`, `cdktn deploy`, and `cdktn destroy` work the same way regardless of the language.

## Prerequisites by language

Templates for Java, C#, and Go also exist in `cdktn init`. This book did not run them. What each one needs is fixed by the template ([`--template`: choose a template](../project/template.md)).

The code that `cdktn get` generates for TypeScript stays TypeScript and goes into `.gen/`. For languages other than TypeScript, a step that translates the code to each language with `jsii` is added, so `cdktn get` takes longer. `--parallelism` decides how many of these translations run at the same time.

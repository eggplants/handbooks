# `cdktn debug`: print environment information

When `cdktn` does not behave as expected, `cdktn debug` collects the information you attach to a bug report. It prints the versions of `cdktn`, Node.js, and the providers together.

```console
$ cd ~/providers-demo
$ cdktn debug
cdktn debug
language: typescript
cdktn-cli: 0.25.1
node: v24.22.2
cdktn: 0.25.1
cdktf: null
constructs: 10.8.1
jsii: null
terraform: 1.13.10
arch: x64
os: linux 7.3.0-11-generic
providers
archive@~> 2.8 (LOCAL)
        terraform provider version: 2.8.1
time@~>0.12 (LOCAL)
        terraform provider version: 0.14.2
@cdktn/provider-local (PREBUILT)
        terraform provider version: 2.9.1
        prebuilt provider version: 15.0.0
        cdktf version: undefined
        cdktn version: ^0.25.0
@cdktn/provider-null (PREBUILT)
        terraform provider version: 3.3.2
        prebuilt provider version: 16.0.0
        cdktf version: undefined
        cdktn version: ^0.25.0
@cdktn/provider-random (PREBUILT)
        terraform provider version: 3.9.1
        prebuilt provider version: 16.0.0
        cdktf version: undefined
        cdktn version: ^0.25.0
```

| Item | Contents |
|---|---|
| `language` | `language` in `cdktf.json` |
| `cdktn-cli`, `node` | The versions of the CLI that is running and of Node.js |
| `cdktn`, `cdktf`, `constructs`, `jsii` | The versions of the libraries installed in the project. `null` if not installed |
| `terraform` | The version of the Terraform or OpenTofu that gets called. The label is `terraform` even for OpenTofu |
| `arch`, `os` | The CPU and the OS |
| `providers` | The installed providers, and whether each is prebuilt (`PREBUILT`) or locally generated |

With `--json`, it prints the same contents as JSON.

```console
$ cdktn debug --json | jq -c 'del(.providers)'
{"language":"typescript","cdktn-cli":"0.25.1","node":"v24.22.2","cdktn":"0.25.1","cdktf":null,"constructs":"10.8.1","jsii":null,"terraform":"1.13.10","arch":"x64","os":"linux 7.3.0-11-generic"}
```

If you run it outside a project directory, `language` is `null`. `cdktn debug` also prints the same information at the end of an error, as `Collecting Debug Information...`.

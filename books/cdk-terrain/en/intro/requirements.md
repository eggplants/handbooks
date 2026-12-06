# Requirements

`cdktn` runs on Node.js and calls either Terraform or OpenTofu. You also need the runtime of the language you write the application in.

## Node.js

The CLI, `cdktn-cli`, requires Node.js 22.23.4 or later (the `engines` field in its `package.json`). The TypeScript project that `cdktn init` creates also sets `node >=22.0` in `engines`. Even when you write the application in a language other than TypeScript, such as Python, you still need Node.js, because the `cdktn` command runs on it.

```console
$ node --version
v24.22.2
```

## Terraform or OpenTofu

What actually changes the infrastructure is the Terraform or OpenTofu that `cdktn` calls. Put one of them on your PATH.

```console
$ tofu version
OpenTofu v1.13.10
on linux_amd64
$ terraform version
Terraform v1.17.2
on linux_amd64
```

`cdktn` warns when it finds a Terraform older than 1.2.0. The `targetVersions` in the `cdktf.json` that `cdktn init` creates lists Terraform 1.5.7 or later and OpenTofu 1.6.0 or later by default. The `cdktn` developers test with Terraform 1.5.7 and 1.16.1 and OpenTofu 1.12.6. The examples in this book ran with OpenTofu 1.13.10.

[Switch between OpenTofu and Terraform](../recipes/engines.md) explains how the choice is made.

`cdktn synth` calls neither Terraform nor OpenTofu, so you can run it in an environment that has neither. `cdktn diff` and `cdktn deploy` stop with a stack trace for the error `spawn tofu ENOENT` when they cannot find `tofu` (or `terraform`) on the PATH.

## Language runtimes

You also need the runtime of the language you write the application in. This book has TypeScript and Python examples.

| Language | What you need |
|---|---|
| TypeScript | Node.js and npm. `cdktn init` runs `npm install` for the template's dependencies |
| Python | Python 3.10 or later and pip (the `requires_python` of the `cdktn` package) |

Templates for Java, C#, and Go also exist, but the book did not run them.

## Operating system

The CI of the `cdktn` repository runs on Linux. Its Windows integration tests are currently disabled, and no macOS CI turned up. The examples in this book ran on Linux (x64).

## Network

Some steps need internet access.

- `cdktn init` and `cdktn provider add` fetch dependencies from npm (or PyPI).
- `tofu init` (which `cdktn diff` and `cdktn deploy` run internally) fetches providers from the registry.
- `cdktn get` fetches the schemas of providers and modules from the registry.

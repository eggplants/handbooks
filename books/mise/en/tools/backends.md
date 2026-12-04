# Backends: install from `npm:` or `github:`

When you write `mise use ripgrep`, where does mise fetch ripgrep from? The source differs from tool to tool: nodejs.org for Node.js, python.org for Python, and so on. mise calls the installation mechanism for each source a backend, and it calls the mapping table that looks up a backend from a tool's name the registry.

![In the registry, a short name becomes a name that includes the backend, and the backend installs the tool from its source](../images/backends.svg)

## The registry: look up the backend from a short name

`mise registry <name>` shows the backends that correspond to that name.

```console
$ mise registry jq
aqua:jqlang/jq asdf:mise-plugins/asdf-jq
$ mise registry ripgrep
aqua:BurntSushi/ripgrep asdf:https://gitlab.com/wt0f/asdf-ripgrep cargo:ripgrep
```

A name in the form `backend:location` is a tool name that spells out the backend. When several are listed, mise picks the first one, from the left, that is usable in your environment. jq is installed through the `aqua` backend, which fetches it from the releases of `jqlang/jq` on GitHub.

The registry in the version this book covers lists 1,079 names. If you do not know the name, `mise search` looks through the descriptions as well.

```console
$ mise search format | head -5
clang-format         format C/C++/Java/JavaScript/JSON/Objective-C/Protobuf/C# code. https://github.com/clang-format
google-java-format   Reformats Java source code to comply with Google Java Style. https://github.com/google/google-java-format
swiftformat          A command-line tool and Xcode Extension for formatting Swift code. https://github.com/nicklockwood/SwiftFormat
terraform-validator  A norms and conventions validator for Terraform. https://github.com/thazelart/terraform-validator
```

## Kinds of backends

The version this book covers has the following backends.

| Backend | Source | Example |
|---|---|---|
| `core` | Language runtimes that mise itself knows how to install | `node`, `python`, `go`, `ruby`, `java`, `rust` |
| `aqua` | Tools registered in the aqua registry. It fetches executables from releases and verifies checksums and signatures | `aqua:jqlang/jq` |
| `github`, `gitlab`, `forgejo` | Executables attached to a repository's releases | `github:casey/just` |
| `npm` | npm packages | `npm:prettier` |
| `pypi` | PyPI packages | `pypi:ruff` |
| `cargo` | crates.io crates | `cargo:ripgrep` |
| `go` | Go modules | `go:github.com/x-motemen/ghq` |
| `gem` | RubyGems packages | `gem:rubocop` |
| `http`, `s3` | Files placed at a URL or in S3 | |
| `asdf`, `vfox` | asdf and vfox plugins | |

There are also `conda`, `dotnet`, `spm`, `packslip`, and `spinel`. You can list them with `mise backends ls`. `ubi` also remains, but using it prints a warning saying that it will be removed in 2027.1.0 and that you should use `github` instead.

## Installing with a specific backend

A tool that has no name in the registry can still be installed if you write it with a backend. Install prettier, an npm package.

```console
$ mise use npm:prettier
mise by @jdx – installing 1 tool
mise ✓ npm:prettier@3.10.1  1.2s
mise ████████████████ 1/1 · installed 1 tool in 1.2s
mise ~/src/api/mise.toml tools: npm:prettier@3.10.1
$ mise exec -- prettier --version
3.10.1
```

A tool from `npm:` is installed not into the project's `node_modules` but into mise's storage, like any other tool. It takes the place of `npm install -g`, but you can choose the version per project. The installer built into mise does the installation, so the `npm` command is not used. However, running prettier requires Node.js, so write `node` in the same `mise.toml` as well. mise does not add `node` automatically.

A tool that puts executables in its GitHub releases can be installed with `github:owner/repository`.

```console
$ mise use github:casey/just
mise by @jdx – installing 1 tool
mise ✓ github:casey/just@1.59.0  696ms  just-1.59.0-x86_64-unknown-linux-musl.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 697ms
mise ~/src/api/mise.toml tools: github:casey/just@1.59.0
$ mise exec -- just --version
just 1.59.0
```

mise picks the file that fits your current OS and CPU from the names of the files attached to the release.

In `mise.toml`, names that contain `:` are enclosed in quotation marks.

```console
$ cat mise.toml
[tools]
node = "22"
jq = "1.7"
"npm:prettier" = "latest"
"github:casey/just" = "latest"
```

## Choosing a backend

Often the same tool can be installed from more than one backend. For ripgrep, `aqua` fetches a prebuilt executable, and `cargo` builds from source. It helps to think in the following order.

1. If the registry has the name, write the short name. The registry lists the recommended backend first.
2. If it does not, use a backend that fetches executables from releases, such as `github:`. It is fast because nothing needs to be built.
3. For tools distributed as language packages, use `npm:`, `pypi:`, `cargo:`, and so on. In most cases, the runtime for that language is also required.

`mise tool` shows which backend a tool was installed with.

```console
$ mise tool github:casey/just
Backend:            github:casey/just
Installed Versions: 1.59.0
Active Version:     1.59.0
Requested Version:  latest
Config Source:      ~/src/api/mise.toml
Tool Options:       [none]
Security:           checksum (sha256)
```

**If the backend differs, mise treats it as a different tool.** `just` (a registry name, installed from `aqua`) and `github:casey/just` install the same executable, but the config key and the install location are different. Agree within your team on which notation to use.

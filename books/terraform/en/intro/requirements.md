# Operating environment

`terraform` is a single executable written in Go, and it needs few things installed to run. Still, depending on the features you use, some missing pieces can get in the way. Before installing, let's see what you need.

## Supported operating systems and CPUs

The 1.17.3 release contains executables for the following combinations (taken from the 16 zip files listed in `terraform_1.17.3_SHA256SUMS`).

| OS | CPU |
|---|---|
| macOS | amd64, arm64 |
| Linux | 386, amd64, arm, arm64, s390x |
| Windows | 386, amd64, arm64 |
| FreeBSD | 386, amd64, arm |
| OpenBSD | 386, amd64 |
| Solaris | amd64 |

Prebuilt executables for Windows on arm64 have been distributed since 1.15.0, and for Linux on s390x since 1.15.4. A distributed zip file has a name that contains the version and `GOOS_GOARCH`, such as `terraform_1.17.3_linux_amd64.zip`. The second line of `terraform version` (such as `on linux_amd64`) tells you the `GOOS_GOARCH` of the executable you have.

## What you need besides the executable

The executable itself does not depend on dynamic libraries. Running `ldd` on Linux gives the following output.

```console
$ ldd "$(which terraform)"
        not a dynamic executable
$ ls -sh "$(which terraform)"
124M /usr/local/bin/terraform
```

`not a dynamic executable` means that the executable is statically linked and loads no shared libraries. The size is about 124 MiB (about 130 MB).

Beyond that, you need the following, depending on the features you use.

- `git`: When you fetch a module whose `source` points to a Git repository, `terraform` calls the `git` command. If you run `terraform init` in an environment with no `git` on the `PATH`, the fetch fails.
- Network: `terraform init` uses it to fetch providers and modules. Even in an environment cut off from the network, providers can come from a mirror that holds what you have already fetched ([The CLI configuration file](../appendix/cli-config.md)). Modules have no mirror setting, so provide a source inside the network or put them at a local path.

Let's see what happens without `git`. Put only `terraform` in a directory, make that directory the `PATH`, and declare a module to be fetched from Git.

```hcl
module "greeting" {
  source = "git::https://example.com/acme/greeting.git"
}
```

```console
$ PATH="$HOME/only-terraform" terraform init
Initializing the backend...

Initializing modules...
Downloading git::https://example.com/acme/greeting.git for greeting...
╷
│ Error: Failed to download module
│
│   on main.tf line 1:
│    1: module "greeting" {
│
│ Could not download module "greeting" (main.tf:1) source code from
│ "git::https://example.com/acme/greeting.git": error downloading
│ 'https://example.com/acme/greeting.git': git must be available and on the
│ PATH
╵
```

## What it connects to

`terraform init` connects to the provider distribution source (the Terraform Registry) and to the download locations it points to. Running `init` with debug logging to fetch one provider, `hashicorp/random`, and counting the places it connected to gives the following.

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}
```

```console
$ cd net
$ TF_LOG=debug terraform init 2>&1 | grep -oE 'https://[a-z.]+' | sort | uniq -c
      3 https://registry.terraform.io
      2 https://releases.hashicorp.com
```

`registry.terraform.io` is asked for the provider's versions and where to download them. The provider's distribution package is fetched from `releases.hashicorp.com`. A provider distributed by someone other than HashiCorp is fetched from a different place. In this count, the queries to Checkpoint described in the next section are turned off with `CHECKPOINT_DISABLE=1`.

## Checking for new versions

When you run a command, `terraform` asks a HashiCorp service called Checkpoint whether a new version has been released and whether there are any announcements. The result is saved in `~/.terraform.d/checkpoint_cache` (`%APPDATA%\terraform.d` on Windows), and a random identifier used to avoid duplicate queries is written to `~/.terraform.d/checkpoint_signature`. If a new version is out, an update notice is appended to the end of the `terraform version` output.

You can turn this query off. Set the environment variable `CHECKPOINT_DISABLE` to a non-empty value, or write `disable_checkpoint = true` in the CLI configuration file, and no query is made and `~/.terraform.d` is not created. `CHECKPOINT_DISABLE=0` also turns it off, because any non-empty value counts as a setting to disable it, whatever the value is. Use this in environments that cannot reach the network, or when you want the output of the examples to stay stable. Every example in this book was run with `CHECKPOINT_DISABLE=1`.

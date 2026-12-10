# The CLI configuration file

A Terraform configuration file (`.tf`) describes the infrastructure to build. The **CLI configuration file**, by contrast, decides how the machine that runs the `terraform` command behaves: where providers are fetched from, the plugin cache, registry credentials, and so on. These settings belong to the machine, not the project, so they do not go into the project's repository.

## Location and loading

Terraform reads the CLI configuration file from these places.

| Location | Contents |
|---|---|
| `~/.terraformrc` | The CLI configuration file. On Windows, `%APPDATA%\terraform.rc` |
| `*.tfrc` and `*.tfrc.json` in `~/.terraform.d/` | Files in the same format. They are read together with the file above. On Windows, `%APPDATA%\terraform.d\` |
| The environment variable `TF_CLI_CONFIG_FILE` | Fixes the file to read to this one path. Files in `~/.terraform.d/` are no longer read |

You can see which files were read by adding `TF_LOG=debug`. Let's try it with two files in place.

```console
$ mkdir -p /home/alice/.terraform.d
```

```hcl
disable_checkpoint = true
```

```hcl
disable_checkpoint_signature = true
```

```console
$ TF_LOG=debug terraform version 2>&1 | grep -E 'Loading CLI|Not reading' | cut -d' ' -f2-
[INFO]  Loading CLI configuration from /home/alice/.terraformrc
[INFO]  Loading CLI configuration from /home/alice/.terraform.d/extra.tfrc
```

Both were read. If you set `TF_CLI_CONFIG_FILE`, only that file is read.

```hcl
disable_checkpoint = true
```

```console
$ export TF_CLI_CONFIG_FILE=/home/alice/only.tfrc
$ TF_LOG=debug terraform version 2>&1 | grep -E 'Loading CLI|Not reading' | cut -d' ' -f2-
[INFO]  Loading CLI configuration from /home/alice/only.tfrc
[DEBUG] Not reading CLI config directory because config location is overridden by environment variable
```

If `TF_CLI_CONFIG_FILE` points to a file that does not exist, a warning appears. In that case the other configuration files are not read either, so none of the settings you wrote in the files are used.

```console
$ export TF_CLI_CONFIG_FILE=/home/alice/typo.tfrc
$ terraform version 2>&1 | head -7
There are some problems with the CLI configuration:
╷
│ Warning: Unable to open CLI configuration file
│
│ The CLI configuration file at "/home/alice/typo.tfrc" does not exist.
╵
```

## Settings you can make

| Setting | What it does |
|---|---|
| `plugin_cache_dir` | The directory of the shared provider cache ([Speed up `terraform init` with the plugin cache](../recipes/plugin-cache.md)) |
| `plugin_cache_may_break_dependency_lock_file` | Uses the package in the cache as it is for a provider that the lock file has no record of (see the same page) |
| `provider_installation` | Where providers are fetched from (covered in this chapter) |
| `credentials "hostname"` | A registry token (covered in this chapter) |
| `credentials_helper "name"` | Receives the token from an external command |
| `disable_checkpoint`, `disable_checkpoint_signature` | Stop the version check request; do not attach an anonymous ID to the request ([Operating environment](../intro/requirements.md)) |
| `host "hostname"` | Specifies by hand the location of services such as the registry |

## Change where providers are fetched from

By default, `terraform init` fetches providers from the registry. To change the source, write a `provider_installation` block. Inside the block, you list the installation methods.

| Installation method | Source |
|---|---|
| `direct` | Fetches directly from the registry |
| `filesystem_mirror` | Fetches from a local directory (a mirror) |
| `network_mirror` | Fetches from a mirror served over https |
| `dev_overrides` | Uses a provider built locally (for provider developers) |

In environments that cannot reach the network, or where you want to control which providers can be used, you use a mirror.

### Create a mirror

`terraform providers mirror` writes the providers that the configuration in the current directory uses, in the form of a mirror, to the directory you specify. Run it on a machine that can reach the registry, and carry the resulting directory to the environment where you use it.

```console
$ mkdir -p cli-demo/app
$ cd cli-demo/app
```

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
$ export TF_CLI_CONFIG_FILE=
$ terraform providers mirror /home/alice/mirror
- Mirroring hashicorp/random...
  - Selected v3.9.1 to meet constraints ~> 3.9
  - Downloading package for linux_amd64...
  - Package authenticated: signed by HashiCorp
$ find /home/alice/mirror -type f | sort
/home/alice/mirror/registry.terraform.io/hashicorp/random/3.9.1.json
/home/alice/mirror/registry.terraform.io/hashicorp/random/index.json
/home/alice/mirror/registry.terraform.io/hashicorp/random/terraform-provider-random_3.9.1_linux_amd64.zip
```

A zip file for the provider and JSON files were created. The JSON files are the index used when you publish the mirror as a `network_mirror`, and they are not used by `filesystem_mirror`.

### Fetch from the mirror

Write the mirror's directory in `filesystem_mirror`. Do not write `direct`.

```hcl
provider_installation {
  filesystem_mirror {
    path = "/home/alice/mirror"
  }
}
```

```console
$ cd ..
$ mkdir use-mirror
$ cp app/main.tf use-mirror/
$ cd use-mirror
$ terraform init -no-color | grep -E 'Installing|Installed'
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (unauthenticated)
```

The mirror has no signature information, so Terraform shows `unauthenticated` instead of `signed by HashiCorp`. The package's correctness is checked with the checksums in the lock file. If it matches none of the checksums in the lock file, `init` stops.

### Providers that are not in the mirror

If you do not write `direct`, Terraform does not query the registry. With a configuration that uses a provider that is not in the mirror, `init` fails.

```console
$ cd ..
$ mkdir need-time
$ cd need-time
```

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
    time = {
      source  = "hashicorp/time"
      version = "~> 0.14"
    }
  }
}
```

```console
$ terraform init -no-color 2>&1 | sed -n '/^Error/,$p'
Error: Failed to query available provider packages

Could not retrieve the list of available versions for provider
hashicorp/time: provider registry.terraform.io/hashicorp/time was not found
in any of the search locations

  - /home/alice/mirror
```

To have Terraform fetch from the registry what is not in the mirror, add `direct` after the mirror.

```hcl
provider_installation {
  filesystem_mirror {
    path = "/home/alice/mirror"
  }
  direct {}
}
```

```console
$ terraform init -no-color | grep -E 'Installing|Installed'
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (unauthenticated)
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
```

`random` was fetched from the mirror and `time` from the registry. When the same version is available through more than one installation method, the one you wrote first is used. If you write `direct` first, that same version is fetched from the registry. The version itself, however, is chosen from the versions available through all the installation methods: the newest one that satisfies the constraints. If a newer version exists that the mirror does not have, it is fetched from the registry even when the mirror is written first.

`filesystem_mirror`, `network_mirror`, and `direct` have the arguments `include` and `exclude`, which narrow down the target providers. In the value you can use `*`, as in `registry.terraform.io/hashicorp/*`. For example, to have the `hashicorp` providers fetched only from the mirror, write the following.

```hcl
provider_installation {
  filesystem_mirror {
    path    = "/home/alice/mirror"
    include = ["registry.terraform.io/hashicorp/*"]
  }
  direct {
    exclude = ["registry.terraform.io/hashicorp/*"]
  }
}
```

### Create a lock file from the mirror

In an environment that uses only a mirror, you can create the lock file from the mirror too. Pass the mirror's directory to `terraform providers lock` with `-fs-mirror`.

```console
$ cd ..
$ mkdir offline-lock
$ cp app/main.tf offline-lock/
$ cd offline-lock
$ terraform providers lock -no-color -fs-mirror=/home/alice/mirror -platform=linux_amd64 | grep -E 'Retrieved|Success'
- Retrieved hashicorp/random 3.9.1 for linux_amd64 (unauthenticated)
Success! Terraform has updated the lock file.
$ cat .terraform.lock.hcl
# This file is maintained automatically by "terraform init".
# Manual edits may be lost in future updates.

provider "registry.terraform.io/hashicorp/random" {
  version     = "3.9.1"
  constraints = "~> 3.9"
  hashes = [
    "h1:g40qr7yDmIpaur4SsK5BcOda3HSo1RJ6zHVMqN4EJ+0=",
  ]
}
```

A lock file made from a mirror contains only `h1:` checksums and no `zh:`.

### A mirror for another platform

`terraform providers mirror` collects only the packages for the platform of the machine it ran on. For example, if you build the mirror on the Mac you develop on and use it in Linux CI, specify all the platforms you will use with `-platform`. If you forget, there is no package for the environment you use, and `init` fails.

```console
$ cd ../app
$ terraform providers mirror -platform=linux_arm64 -platform=darwin_arm64 /home/alice/mirror-arm | grep Downloading
  - Downloading package for linux_arm64...
  - Downloading package for darwin_arm64...
```

```hcl
provider_installation {
  filesystem_mirror {
    path = "/home/alice/mirror-arm"
  }
}
```

```console
$ cd ..
$ mkdir wrong-platform
$ cp app/main.tf wrong-platform/
$ cd wrong-platform
$ terraform init -no-color 2>&1 | sed -n '/^Error/,$p'
Error: Incompatible provider version

Provider registry.terraform.io/hashicorp/random v3.9.1 does not have a
package available for your current platform, linux_amd64.

Provider releases are separate from Terraform CLI releases, so not all
providers are available for all platforms. Other versions of this provider
may have different platforms supported.
```

The environment where we ran this example is `linux_amd64`. The mirror has only `linux_arm64` and `darwin_arm64`, so it failed.

### Places you can use without writing any configuration

If you do not write `provider_installation`, Terraform first looks in certain directories as mirrors. If the provider is not in any of them, it fetches it from the registry. If a directory has even one version of the provider, Terraform does not query the registry, so `init` fails when no version satisfies the constraints. On Linux, it looks in this order: `terraform.d/plugins` in the working directory, `~/.terraform.d/plugins`, `~/.local/share/terraform/plugins`, `/usr/local/share/terraform/plugins`, and `/usr/share/terraform/plugins`. Inside a directory, use the same layout that `terraform providers mirror` writes.

Let's delete the configuration file and put the mirror in `~/.terraform.d/plugins`.

```console
$ rm /home/alice/.terraformrc
$ cp -r /home/alice/mirror /home/alice/.terraform.d/plugins
$ cd ..
$ mkdir implied
$ cp app/main.tf implied/
$ cd implied
$ terraform init -no-color | grep -E 'Installing|Installed'
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (unauthenticated)
```

It was fetched from the mirror even though we wrote no configuration.

### Other installation methods

`network_mirror` fetches from a mirror served over https. Write the mirror's URL in `url`. An `http` URL cannot be used and gives the error `the mirror must be at an https: URL`. If you serve the directory that `terraform providers mirror` wrote from a static file server, it becomes a network mirror. We did not run this in this book.

```hcl
provider_installation {
  network_mirror {
    url = "https://mirror.example.com/providers/"
  }
}
```

`dev_overrides` is a setting for people who develop providers to use what they built locally. It skips both the version constraint and the checksum check, and uses the provider in the specified directory. When you run `init`, `validate`, `plan`, `apply`, `destroy`, and similar commands, the warning `Provider development overrides are in effect` appears. It does not appear for `version` or `fmt`. Write it before the other installation methods. To distribute released providers, use a mirror.

## Credentials

When you use providers or modules from a private registry, you pass a token for each registry hostname. There are three main ways to pass it. We did not run them in this book, because they need a registry and an account.

| How to pass it | How to write it |
|---|---|
| The CLI configuration file | `credentials "registry.example.com" { token = "..." }` |
| An environment variable | `TF_TOKEN_registry_example_com`. In the hostname, replace `.` with `_` and `-` with `__` |
| `terraform login hostname` | If the registry supports it, it obtains a token. Unless you have set `credentials_helper`, it saves the token to `~/.terraform.d/credentials.tfrc.json`. Remove it with `terraform logout` |

A token written in a configuration file stays in plain text. Watch the file's permissions, and do not put it in a repository.

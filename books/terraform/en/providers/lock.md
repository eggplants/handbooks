# The lock file and upgrades

After `terraform init` selects provider versions, it writes the result to `.terraform.lock.hcl`. Later runs of `init` use the versions recorded there. This lets everyone on the team and CI use the same provider versions.

![init picks a version from the range the version constraint allows and records it in the lock file. Later runs of init use the version in the lock file. Only when -upgrade is added does it pick again](../images/lock.svg)

## What the lock file contains

```console
$ mkdir lock
$ cd lock
```

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "3.8.1"
    }
  }
}
```

```console
$ terraform init -no-color | grep -E 'Installing|Installed'
- Installing hashicorp/random v3.8.1...
- Installed hashicorp/random v3.8.1 (signed by HashiCorp)
$ cat .terraform.lock.hcl
# This file is maintained automatically by "terraform init".
# Manual edits may be lost in future updates.

provider "registry.terraform.io/hashicorp/random" {
  version     = "3.8.1"
  constraints = "3.8.1"
  hashes = [
    "h1:Eexl06+6J+s75uD46+WnZtpJZYRVUMB0AiuPBifK6Jc=",
    "zh:08dd03b918c7b55713026037c5400c48af5b9f468f483463321bd18e17b907b4",
    "zh:0eee654a5542dc1d41920bbf2419032d6f0d5625b03bd81339e5b33394a3e0ae",
    "zh:229665ddf060aa0ed315597908483eee5b818a17d09b6417a0f52fd9405c4f57",
    "zh:2469d2e48f28076254a2a3fc327f184914566d9e40c5780b8d96ebf7205f8bc0",
    "zh:37d7eb334d9561f335e748280f5535a384a88675af9a9eac439d4cfd663bcb66",
    "zh:741101426a2f2c52dee37122f0f4a2f2d6af6d852cb1db634480a86398fa3511",
    "zh:78d5eefdd9e494defcb3c68d282b8f96630502cac21d1ea161f53cfe9bb483b3",
    "zh:a902473f08ef8df62cfe6116bd6c157070a93f66622384300de235a533e9d4a9",
    "zh:b85c511a23e57a2147355932b3b6dce2a11e856b941165793a0c3d7578d94d05",
    "zh:c5172226d18eaac95b1daac80172287b69d4ce32750c82ad77fa0768be4ea4b8",
    "zh:dab4434dba34aad569b0bc243c2d3f3ff86dd7740def373f2a49816bd2ff819b",
    "zh:f49fd62aa8c5525a5c17abd51e27ca5e213881d58882fd42fec4a545b53c9699",
  ]
}
```

A `provider` block contains the following.

| Item | Meaning |
|---|---|
| `version` | The selected version |
| `constraints` | The version constraint at the time of selection |
| `hashes` | Checksums of the downloaded provider |

In `hashes`, the entries beginning with `zh:` are checksums of the zip files for each platform that the registry publishes. The entries beginning with `h1:` are checksums computed from the contents of the files after extraction. `terraform init` checks whether the downloaded provider matches one of the checksums. If it matches none, Terraform suspects tampering or corruption and stops.

Put the lock file under version control, such as Git. Do not include the `.terraform/` directory.

## The locked version takes precedence

When a lock file exists, `init` keeps using the recorded version even if you loosen the constraint. Let's loosen the constraint to `~> 3.8`. That range includes `3.9.1`, but the locked `3.8.1` is in the range too.

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.8"
    }
  }
}
```

```console
$ terraform init -no-color | grep -E 'Reusing|Installing|Installed|Using'
- Reusing version 3.8.1 of hashicorp/random from the dependency lock file
- Using previously-installed hashicorp/random v3.8.1
```

`Reusing version 3.8.1 of hashicorp/random from the dependency lock file` is displayed: although the constraint allows `3.9.1`, `3.8.1` stayed in use. To bring in a newer version, add `-upgrade`.

```console
$ terraform init -upgrade -no-color | grep -E 'Finding|Installing|Installed'
- Finding hashicorp/random versions matching "~> 3.8"...
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
$ grep -E '^  version|constraints' .terraform.lock.hcl
  version     = "3.9.1"
  constraints = "~> 3.8"
```

The newest version that satisfies the constraint, `3.9.1`, was selected, and the lock file was rewritten.

When the constraint no longer matches the locked version, `init` stops. Let's put the constraint back to `3.8.1`.

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "3.8.1"
    }
  }
}
```

```console
$ terraform init
Initializing the backend...

Initializing provider plugins...
- Reusing version 3.9.1 of hashicorp/random from the dependency lock file
╷
│ Error: Failed to query available provider packages
│
│ Could not retrieve the list of available versions for provider
│ hashicorp/random: locked provider registry.terraform.io/hashicorp/random
│ 3.9.1 does not match configured version constraint 3.8.1; must use terraform
│ init -upgrade to allow selection of new versions
│
│ To see which modules are currently depending on hashicorp/random and what
│ versions are specified, run the following command:
│     terraform providers
╵
```

The message says the locked version does not satisfy the constraint and tells you to use `terraform init -upgrade`. Let's bring in a version that matches the constraint again.

```console
$ terraform init -upgrade -no-color | grep -E 'Installing|Installed'
- Installing hashicorp/random v3.8.1...
- Installed hashicorp/random v3.8.1 (signed by HashiCorp)
```

## Add checksums for other platforms

The `h1:` checksum that `terraform init` writes covers only the environment where you ran `init` (the pair of OS and CPU). When environments are mixed, such as developers on macOS and CI on Linux, the lock file lacks the `h1:` entries for the other environments. If you download directly from the registry, you are fine, because `zh:` can verify the download.

When you get a provider from already-extracted files, as the plugin cache does, only `h1:` is used for verification. If the lock file has only `h1:` entries for other environments, the plugin cache is not used and the provider is fetched again from the registry ([Speed up `terraform init` with the plugin cache](../recipes/plugin-cache.md)). When you get a provider from a mirror, the package is also checked against the checksums in the lock file ([The CLI configuration file](../appendix/cli-config.md)).

`terraform providers lock` downloads the provider for the platforms you specify and adds the checksums to the lock file.

```console
$ terraform providers lock -platform=linux_arm64 -platform=darwin_arm64 -platform=windows_amd64
- Fetching hashicorp/random 3.8.1 for linux_arm64...
- Retrieved hashicorp/random 3.8.1 for linux_arm64 (signed by HashiCorp)
- Fetching hashicorp/random 3.8.1 for darwin_arm64...
- Retrieved hashicorp/random 3.8.1 for darwin_arm64 (signed by HashiCorp)
- Fetching hashicorp/random 3.8.1 for windows_amd64...
- Retrieved hashicorp/random 3.8.1 for windows_amd64 (signed by HashiCorp)
- Obtained hashicorp/random checksums for linux_arm64; Additional checksums for this platform are now tracked in the lock file
- Obtained hashicorp/random checksums for darwin_arm64; Additional checksums for this platform are now tracked in the lock file
- Obtained hashicorp/random checksums for windows_amd64; Additional checksums for this platform are now tracked in the lock file

Success! Terraform has updated the lock file.

Review the changes in .terraform.lock.hcl and then commit to your
version control system to retain the new checksums.
$ grep -c '"h1:' .terraform.lock.hcl
4
```

The `h1:` lines grew to four: one for the environment where we ran it and one for each of the three platforms we specified. To avoid the lock file being rewritten each time someone runs `init` in a different environment, register all the environments the team uses in one go with `providers lock`.

## Use the lock file without rewriting it

In CI, you want to use only the versions written in the lock file and not let anything rewrite it. With `-lockfile=readonly`, `init` does not update the lock file. If a version that is not in the lock is needed, it stops with an error.

```console
$ terraform init -lockfile=readonly -no-color | grep -E 'Reusing|Installing|Installed|Terraform has been'
- Reusing version 3.8.1 of hashicorp/random from the dependency lock file
Terraform has been successfully initialized!
```

Update the lock file only when a developer upgrades on purpose.

# Speed up `terraform init` with the plugin cache

`terraform init` saves providers into `.terraform/` in the working directory. If you have 10 working directories that use the same provider, it is downloaded 10 times and uses the disk space of 10 copies. The **plugin cache** is a mechanism that puts a provider in one shared directory, just once, and has each working directory point to it.

![Without a plugin cache, each working directory downloads the provider. With a cache, the provider is downloaded only once, and each working directory points to the provider in the cache](../images/plugin-cache.svg)

## Without a cache

First, let's install two providers without using the cache.

```console
$ mkdir cache-demo
$ cd cache-demo
$ mkdir plain first second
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
$ cd plain
$ terraform init -no-color | grep -E 'Installing|Installed|Using'
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
$ du -sh .terraform
35M     .terraform
```

`.terraform` holds the actual provider files, so it comes to about 35 MB. If another directory uses the same provider, it is downloaded again and uses the same amount of space.

## Specify it with an environment variable

Create a cache directory and specify it in the environment variable `TF_PLUGIN_CACHE_DIR`.

```console
$ mkdir -p /home/alice/.terraform.d/plugin-cache
$ export TF_PLUGIN_CACHE_DIR=/home/alice/.terraform.d/plugin-cache
$ cd ../first
$ cp ../plain/main.tf .
$ terraform init -no-color | grep -E 'Installing|Installed|Using'
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
```

The cache was empty, so the providers were downloaded and placed in the cache. Inside the cache, directories are nested in the order of the registry hostname, namespace, provider name, and version, and below that is a directory for the platform, such as `linux_amd64`. The output below goes down to the version directories.

```console
$ find /home/alice/.terraform.d/plugin-cache -mindepth 3 -maxdepth 4 | sort
/home/alice/.terraform.d/plugin-cache/registry.terraform.io/hashicorp/random
/home/alice/.terraform.d/plugin-cache/registry.terraform.io/hashicorp/random/3.9.1
/home/alice/.terraform.d/plugin-cache/registry.terraform.io/hashicorp/time
/home/alice/.terraform.d/plugin-cache/registry.terraform.io/hashicorp/time/0.14.2
```

If another working directory uses the same provider, this time the one in the cache is used. In a real project, the lock file is in the repository. Here we copy the lock file from `first` to get the same situation.

```console
$ cd ../second
$ cp ../first/main.tf ../first/.terraform.lock.hcl .
$ terraform init -no-color | grep -E 'Installing|Installed|Using'
- Using hashicorp/random v3.9.1 from the shared cache directory
- Using hashicorp/time v0.14.2 from the shared cache directory
```

`Using ... from the shared cache directory` was displayed, and nothing was downloaded. Let's look at the size of `.terraform`.

```console
$ du -sh .terraform
40K     .terraform
$ du -shL .terraform
35M     .terraform
```

`du -sh` counts without following links, so it is 40 KB. With `-L`, it counts what the links point to, and it becomes 35 MB. The providers inside `.terraform` are links that point to the same directories inside the cache.

```console
$ readlink .terraform/providers/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64
/home/alice/.terraform.d/plugin-cache/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64
```

## When the directory does not exist

If you specify a directory that does not exist in `TF_PLUGIN_CACHE_DIR`, an `Error` is displayed. However, `init` does not stop, and the exit code is 0 too. Terraform creates the directory and places the providers there.

```console
$ cd ..
$ mkdir missing
$ cp plain/main.tf missing/
$ cd missing
$ export TF_PLUGIN_CACHE_DIR=/home/alice/cache-not-yet
$ terraform init -no-color > init.log 2>&1; echo "exit code: $?"
exit code: 0
$ grep -E 'Error|Installing|Installed' init.log
│ Error: The specified plugin cache dir /home/alice/cache-not-yet cannot be opened: stat /home/alice/cache-not-yet: no such file or directory
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
$ ls /home/alice/cache-not-yet
registry.terraform.io
```

## Specify it in the CLI configuration file

If setting the environment variable every time is a nuisance, write it in `plugin_cache_dir` of the CLI configuration file. The CLI configuration file is `.terraformrc` in the home directory ([The CLI configuration file](../appendix/cli-config.md)). Environment variables such as `$HOME` in the value are expanded.

```hcl
plugin_cache_dir = "$HOME/.terraform.d/plugin-cache"
```

When the environment variable `TF_PLUGIN_CACHE_DIR` is set, it takes precedence. To confirm that the setting in the configuration file is used, we try it with the environment variable emptied.

```console
$ cd ..
$ mkdir by-rc
$ export TF_PLUGIN_CACHE_DIR=
$ cd by-rc
$ cp ../first/main.tf ../first/.terraform.lock.hcl .
$ terraform init -no-color | grep -E 'Installing|Installed|Using'
- Using hashicorp/random v3.9.1 from the shared cache directory
- Using hashicorp/time v0.14.2 from the shared cache directory
```

## The relationship with the lock file

If the lock file has no record of the provider, Terraform does not use the package in the cache, even when the cache has the same version. It fetches the provider again from the registry and puts it back into the cache. This is because it wants to record as many checksums as possible in the lock file, including those for other platforms.

```console
$ cd ..
$ mkdir no-lock
$ cp first/main.tf no-lock/
$ cd no-lock
$ terraform init -no-color | grep -E 'Installing|Installed|Using'
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
$ grep -c 'zh:' .terraform.lock.hcl
26
```

Even though the providers were in the cache, `Installing` was displayed. The package fetched again is placed in the cache, and `.terraform` becomes a link to it. The lock file got several checksums beginning with `zh:` for each provider ([The lock file and upgrades](../providers/lock.md)).

The same thing happens even when the lock file has an `h1:` checksum, if it does not match the package in the cache. The package in the cache is not used, and the provider is fetched again from the registry. This is what happens when you use a lock file made on macOS in Linux CI. To imitate a lock file made in another environment, we try rewriting `h1:` to a different value.

```console
$ cd ..
$ mkdir other-platform
$ cp first/main.tf other-platform/
$ cd other-platform
$ sed 's/"h1:[^"]*"/"h1:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="/' ../first/.terraform.lock.hcl > .terraform.lock.hcl
$ terraform init -no-color | grep -E 'Reusing|Installing|Installed|Using'
- Reusing version 3.9.1 of hashicorp/random from the dependency lock file
- Reusing version 0.14.2 of hashicorp/time from the dependency lock file
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
$ grep -c 'h1:' .terraform.lock.hcl
4
```

`Installing` was displayed. `h1:` is now on 4 lines. For each of the two providers, the rewritten value and the value for the current environment are listed side by side.

### Use the cache without a record

When you want to use the package in the cache as it is for a provider that the lock file has no record of, write `plugin_cache_may_break_dependency_lock_file = true` in the CLI configuration file. Putting `1` in the environment variable `TF_PLUGIN_CACHE_MAY_BREAK_DEPENDENCY_LOCK_FILE` does the same.

```hcl
plugin_cache_dir                            = "$HOME/.terraform.d/plugin-cache"
plugin_cache_may_break_dependency_lock_file = true
```

```console
$ cd ..
$ mkdir may-break
$ cp first/main.tf may-break/
$ cd may-break
$ terraform init -no-color | grep -E 'Installing|Installed|Using'
- Using hashicorp/random v3.9.1 from the shared cache directory
- Using hashicorp/time v0.14.2 from the shared cache directory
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

provider "registry.terraform.io/hashicorp/time" {
  version     = "0.14.2"
  constraints = "~> 0.14"
  hashes = [
    "h1:eQRXh8mZFlUJfzYXKdaYRHRMhiS2cFyCfgP1mjkrtuI=",
  ]
}
```

The cache was used even without a lock file. However, the lock file got only one `h1:` per provider and no `zh:`. `h1:` is a checksum computed from the package on the current machine, and it does not include entries for other platforms. If you share the lock file across several platforms, do not use this setting. Record the entries for the platforms you need with `terraform providers lock` beforehand.

With this setting, the package in the cache is used only when the lock file has no record of the provider. As in the example above, when `h1:` is recorded and does not match the package in the cache, enabling it does not make Terraform fetch the provider again, and `init` stops with an error. The message says `doesn't match any of the checksums recorded in the dependency lock file`. You decide which one to treat as correct, by removing the record from the lock file or by removing the mismatched package from the cache.

## Cautions when using it

- Terraform does not delete providers in the cache. Delete versions you no longer use by hand.
- The behavior when several `terraform init` runs use the same cache directory at the same time is not guaranteed. The comment in the source code calls it "undefined". Avoid setups where parallel jobs share a single cache.
- In an environment that cannot create symbolic links, files are copied instead of linked. In that case, the space used per working directory is not reduced.

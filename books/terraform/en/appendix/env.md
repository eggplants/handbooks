# Environment variables

You can change how Terraform behaves with environment variables too. They are useful in places like CI, where it is hard to rewrite the command line or the configuration files. We have organized the main environment variables that the `terraform` command reads by what they do. For the ones we ran and checked, we attach the output.

## Input and how commands run

| Variable | What it does |
|---|---|
| `TF_VAR_name` | Passes the value of an input variable ([Passing variable values and their precedence](../values/passing.md)) |
| `TF_INPUT` | With `false` or `0`, it is the same as `-input=false` |
| `TF_IN_AUTOMATION` | With any non-empty value, it stops printing guidance that assumes a person is watching the screen |
| `TF_CLI_ARGS` | Adds options to every subcommand |
| `TF_CLI_ARGS_subcommand` | Adds options only to the specified subcommand (for example `TF_CLI_ARGS_plan`) |
| `TF_WORKSPACE` | Decides which workspace to use |

The following examples use a configuration with one variable, `env`.

```console
$ mkdir env-demo
$ cd env-demo
```

```hcl
variable "env" {
  type = string
}

resource "terraform_data" "app" {
  input = "${var.env}: ${terraform.workspace}"
}

output "app" {
  value = terraform_data.app.output
}
```

### `TF_INPUT`

If a variable has no value, `terraform plan` asks for input. If you put `0` or `false` in `TF_INPUT`, it does not ask and ends with an error. In CI, this keeps a job from stopping while it waits for input.

```console
$ TF_INPUT=0 terraform plan -no-color 2>&1 | grep '^Error'
Error: No value for required variable
```

### `TF_IN_AUTOMATION`

If you put in a non-empty value, guidance that assumes a person is running the command at a prompt is no longer printed. For example, `terraform plan` prints a note when you did not use `-out`.

```console
$ terraform plan -no-color -var env=ci | sed -n '/^Note:/,$p'
Note: You didn't use the -out option to save this plan, so Terraform can't
guarantee to take exactly these actions if you run "terraform apply" now.
$ TF_IN_AUTOMATION=1 terraform plan -no-color -var env=ci | sed -n '/^Note:/,$p'
```

In the second run, `Note:` did not appear. The guidance about the next operation that `terraform init` prints at the end disappears in the same way.

### `TF_CLI_ARGS`

Options you write in `TF_CLI_ARGS_plan` are added to the command line of `terraform plan`. The value is split on whitespace, as a shell would.

```console
$ TF_CLI_ARGS_plan='-var env=ci' terraform plan -no-color | grep '+ input'
      + input  = "ci: default"
```

If you write the same option on the command line too, the command line wins, because the options from the environment variable are placed before the command-line arguments.

```console
$ TF_CLI_ARGS_plan='-var env=ci' terraform plan -no-color -var env=dev | grep '+ input'
      + input  = "dev: default"
```

`TF_CLI_ARGS`, whose name has no subcommand, is added to every subcommand. If it contains an option that a subcommand does not accept, that subcommand fails. The message differs by subcommand: for `version` or `output` it is `Failed to parse command-line flags`, and for `fmt` it is `flag provided but not defined`. If you know which subcommand you want to add options to, use `TF_CLI_ARGS_subcommand`.

### `TF_WORKSPACE`

`TF_WORKSPACE` decides which workspace to use, in place of the workspace chosen with `terraform workspace select`. It is not an error even if you have not created the workspace.

```console
$ terraform apply -auto-approve -var env=a -no-color | grep -E '^app|Apply complete'
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
app = "a: default"
$ TF_WORKSPACE=staging terraform apply -auto-approve -var env=a -no-color | grep -E '^app|Apply complete'
Apply complete! Resources: 1 added, 0 changed, 0 destroyed.
app = "a: staging"
$ terraform workspace list
* default
  staging
```

We had not created `staging`, yet the second `apply` created all the resources in an empty state. The workspace was created as well. The same thing happens if you mistype the name, so you can end up applying to a different state without noticing. While `TF_WORKSPACE` is set, `workspace select` is refused with an error. `workspace new` is also refused when you try to create a name different from `TF_WORKSPACE`.

## `TF_DATA_DIR`: where `.terraform` lives

`TF_DATA_DIR` changes the location of the `.terraform` directory.

```console
$ cd ..
$ mkdir data-dir
$ cd data-dir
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

resource "random_pet" "x" {}
```

```console
$ TF_DATA_DIR=/home/alice/data terraform init -no-color | grep Installed
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
$ ls -A
.terraform.lock.hcl  main.tf
$ ls /home/alice/data
providers
```

No `.terraform` was created in the working directory, and only the lock file `.terraform.lock.hcl` remained. The provider went into `TF_DATA_DIR`. You need to pass the same value to later `plan` and `apply` runs too. If you do not, Terraform looks inside `.terraform` and cannot find the provider.

```console
$ terraform plan -no-color 2>&1 | grep '^Error'
Error: Required plugins are not installed
```

## Logs

| Variable | What it does |
|---|---|
| `TF_LOG` | The log level: `TRACE`, `DEBUG`, `INFO`, `WARN`, `ERROR`, `OFF`. `JSON` prints `TRACE` logs as JSON. If `TF_LOG_CORE` and `TF_LOG_PROVIDER` are not set either, no logs are printed |
| `TF_LOG_PATH` | The file to write the log to. If the file exists, it appends. When this is set, the log no longer goes to standard error |
| `TF_LOG_CORE` | The log level for Terraform core. It is used when `TF_LOG` is empty |
| `TF_LOG_PROVIDER` | The log level for providers. It can be set separately from `TF_LOG` |

Let's write the log to a file and look at its first few lines.

```console
$ TF_LOG=info TF_LOG_PATH=/home/alice/terraform.log terraform version
Terraform v1.17.3
on linux_amd64
+ provider registry.terraform.io/hashicorp/random v3.9.1
$ head -n 3 /home/alice/terraform.log | cut -d' ' -f2-
[INFO]  Terraform version: 1.17.3
[INFO]  Go runtime version: go1.26.11
[INFO]  CLI args: []string{"terraform", "version"}
```

If you misspell the level, it prints a warning and runs at `TRACE`, the most detailed level.

```console
$ TF_LOG=loud terraform version 2>&1 | grep -o 'Invalid log level.*ERROR OFF]'
Invalid log level: "LOUD". Defaulting to level: TRACE. Valid levels are: [TRACE DEBUG INFO WARN ERROR OFF]
```

The log records the arguments of the command that was run. A value passed with `-var` appears as it is. A value passed through the environment variable `TF_VAR_name` does not appear.

```console
$ TF_LOG=info terraform plan -no-color -var env=s3cret 2>&1 | grep 'CLI args' | cut -d' ' -f2-
[INFO]  CLI args: []string{"terraform", "plan", "-no-color", "-var", "env=s3cret"}
$ TF_VAR_env=s3cret TF_LOG=info terraform plan -no-color 2>&1 | grep 'CLI args' | cut -d' ' -f2-
[INFO]  CLI args: []string{"terraform", "plan", "-no-color"}
```

Where sensitive information is left behind is summarized in [Handling sensitive information](../secrets/README.md).

## Other variables

| Variable | What it does |
|---|---|
| `TF_CLI_CONFIG_FILE` | The location of the CLI configuration file ([The CLI configuration file](cli-config.md)) |
| `TF_PLUGIN_CACHE_DIR` | The plugin cache directory ([Speed up `terraform init` with the plugin cache](../recipes/plugin-cache.md)) |
| `TF_PLUGIN_CACHE_MAY_BREAK_DEPENDENCY_LOCK_FILE` | With any value other than empty or `0`, uses the package in the cache as it is for a provider that the lock file has no record of. `false` also enables it (see the same page) |
| `TF_TOKEN_hostname` | A registry token. In the hostname, replace `.` with `_` and `-` with `__` ([The CLI configuration file](cli-config.md)) |
| `CHECKPOINT_DISABLE` | With any non-empty value, stops the version check request ([Operating environment](../intro/requirements.md)) |
| `TF_REGISTRY_CLIENT_TIMEOUT` | How long to wait for a request to the registry, in seconds. The default is 10 |
| `TF_REGISTRY_DISCOVERY_RETRY` | How many times to retry a request to the registry. The default is 1 |
| `TF_APPEND_USER_AGENT` | Appends this string to the end of the User-Agent that Terraform uses |
| `TF_STATE_PERSIST_INTERVAL` | The interval, in seconds, at which state is saved to the backend during `apply`. The default is 20. Only values greater than 20 are used |
| `TF_REATTACH_PROVIDERS` | Connects to a provider process that is already running. It is for provider developers, and `init` does not install this provider |

Variables related to HCP Terraform (such as `TF_CLOUD_ORGANIZATION`) are not covered in this book.

## Backend and provider variables

Backends and providers each have environment variables that they read. For example, the `pg` backend can read its connection string `conn_str` from `PG_CONN_STR`. If you pass the value through an environment variable, it is not left in the configuration file, on the command line, or in `.terraform/` ([Handling sensitive information](../secrets/README.md)). The names of the environment variables are written in the argument descriptions in the backend's or provider's documentation.

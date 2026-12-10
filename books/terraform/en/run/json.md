# `-json`: machine-readable output

Output meant for people is not suited to processing in scripts. When the wording changes, the lines you were cutting out with `grep` are no longer found. With `-json`, you can get the same content as JSON. This format fixes the names and structure of its fields so that programs that read it can parse it easily.

`-json` produces output in two ways.

| How it is produced | Commands | Shape |
|---|---|---|
| Streams progress | `plan`, `apply`, `init`, `test`, `query` | One JSON object per line, in the order of processing |
| Prints the result as a whole | `show`, `output`, `validate`, `version`, and others | The whole result as a single JSON document |

The examples in this chapter use `jq` to extract the parts we need from the JSON.

```console
$ mkdir json-demo
$ cd json-demo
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

variable "token" {
  type      = string
  sensitive = true
}

resource "random_pet" "a" {}

output "pet" {
  value = random_pet.a.id
}

output "token" {
  value     = var.token
  sensitive = true
}
```

## Streaming progress: `plan` and `apply`

`terraform plan -json` prints what happens while the plan is made, as one JSON object per line. `-json` is not listed in `terraform plan -help`, but both `plan` and `apply` accept the option.

```console
$ export TF_VAR_token=s3cret
$ terraform plan -json | head -1
{"@level":"info","@message":"Terraform 1.17.3","@module":"terraform.ui","@timestamp":"2026-12-09T21:59:22.936164Z","terraform":"1.17.3","type":"version","ui":"1.3"}
```

Every line has `@level`, `@message`, `@module`, `@timestamp`, and `type`. `@message` is the same content in a form people can read. `type` tells what kind of line it is. When the state is empty, as in this example, a plan produces these types. When resources already exist, `refresh_start` and `refresh_complete`, which report the progress of the refresh, also appear.

```console
$ terraform plan -json | jq -r '.type' | sort | uniq -c
      1 change_summary
      1 outputs
      1 planned_change
      1 version
```

`planned_change` is the plan for each resource, and `change_summary` is the tally that corresponds to `Plan: 1 to add ...`. Let's pull out the contents of each.

```console
$ terraform plan -json | jq -c 'select(.type=="planned_change") | {addr: .change.resource.addr, action: .change.action}'
{"addr":"random_pet.a","action":"create"}
$ terraform plan -json | jq -c 'select(.type=="change_summary") | .changes'
{"add":1,"change":0,"import":0,"remove":0,"action_invocation":0,"action_fail":0,"operation":"plan"}
```

`apply -json` also prints `apply_start` and `apply_complete`. With `-json` it cannot ask for approval, so it needs `-auto-approve` or a saved plan. Without either, it ends with the error `Plan file or auto-approve required`.

```console
$ terraform apply -auto-approve -json | jq -r '.type' | uniq
version
planned_change
change_summary
outputs
apply_start
apply_complete
change_summary
outputs
```

The last `outputs` is the output values. For a sensitive output value, only `sensitive: true` and the value's type appear, and the value is not included.

```console
$ terraform apply -auto-approve -json | jq -c 'select(.type=="outputs") | .outputs'
{"pet":{"sensitive":false,"action":"noop"},"token":{"sensitive":true,"action":"noop"}}
{"pet":{"sensitive":false,"type":"string","value":"renewed-anteater"},"token":{"sensitive":true,"type":"string"}}
```

Errors come out as JSON too, as the lines whose `type` is `diagnostic`. Let's cause an error by running without passing a value for the variable. `env -u TF_VAR_token` removes the environment variable `TF_VAR_token` and runs the command that follows.

```console
$ env -u TF_VAR_token terraform plan -json -input=false | jq -c 'select(.type=="diagnostic") | .diagnostic | {severity, summary}'
{"severity":"error","summary":"No value for required variable"}
```

Adding `-json` does not change the exit code. On an error, it ends with a non-zero code.

```console
$ env -u TF_VAR_token terraform plan -json -input=false > /dev/null; echo $?
1
```

## Printing the result as a whole

The following commands print their result as a single JSON document.

```console
$ terraform version -json
{
  "format_version": "1.0",
  "terraform_version": "1.17.3",
  "platform": "linux_amd64",
  "provider_selections": {
    "registry.terraform.io/hashicorp/random": "3.9.1"
  },
  "terraform_outdated": false
}
$ terraform validate -json
{
  "format_version": "1.0",
  "valid": true,
  "error_count": 0,
  "warning_count": 0,
  "diagnostics": []
}
```

`valid` and `error_count` tell you the result of the validation. If the configuration has a mistake, `diagnostics` holds its location and content.

```hcl
resource "random_pet" "x" {
  lenght = 2
}
```

```console
$ terraform validate -json | jq -c '{valid, error_count, diagnostics: [.diagnostics[] | {severity, summary}]}'
{"valid":false,"error_count":1,"diagnostics":[{"severity":"error","summary":"Unsupported argument"}]}
```

`terraform show -json` prints the state as JSON. The resource values are listed in `values.root_module.resources`.

```console
$ terraform show -json | jq -c '.values.root_module.resources[] | {address, type, values}'
{"address":"random_pet.a","type":"random_pet","values":{"id":"renewed-anteater","keepers":null,"length":2,"prefix":null,"separator":"-"}}
```

If you pass a saved plan, it prints the plan as JSON ([`-out`: save a plan and apply it](plan-file.md)).

`terraform output -json` prints the output values along with their types.

```console
$ terraform output -json
{
  "pet": {
    "sensitive": false,
    "type": "string",
    "value": "renewed-anteater"
  },
  "token": {
    "sensitive": true,
    "type": "string",
    "value": "s3cret"
  }
}
```

A sensitive output value is marked `sensitive: true`, but its value is printed as it is. Unlike the screens of `plan` and `apply`, `output -json` does not hide values. When you store the JSON in logs or artifacts, remember that it contains sensitive values.

To put a string output value into a shell variable, you can use `-raw`, which prints it without quotation marks.

```console
$ terraform output -raw pet; echo
renewed-anteater
```

## Commands that can print `-json`

The main commands that accept `-json` are as follows. `plan` and `apply` are not listed in `-help`, but they accept it.

| Command | What the JSON contains |
|---|---|
| `plan`, `apply` | Progress of planning and applying (one JSON object per line) |
| `init` | Progress of initialization (one JSON object per line) |
| `show` | The contents of the state or of a plan file |
| `output` | The list of output values, or one of them |
| `validate` | The result of validation |
| `version` | The versions of Terraform and providers |
| `providers schema` | The providers' schemas |
| `state show` | The state of one resource |
| `state identities` | The list of resource identities (`-json` is required) |
| `modules` | The list of module calls |
| `workspace list` | The list of workspaces |
| `metadata functions` | The names of built-in functions and the types of their arguments and return values |
| `test` | Progress of tests |
| `query` | The results of resource discovery (not covered in this book) |

Many of these JSON documents include `format_version`. The shape of the output can change, so a program that reads it should check the format version before processing.

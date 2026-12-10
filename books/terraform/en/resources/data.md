# `data`: read existing information

A data source brings information about something that already exists into the configuration. Unlike a resource, it does not create or change anything. Use it when you want to use, in the configuration, a value that is decided outside Terraform, such as the contents of a file, a value that another configuration has published, or information you can get over HTTP.

## Write a data source

Write `data "<type>" "<name>"`. To refer to it, write `data.<type>.<name>.<attribute>`, with `data.` at the start. Let's read a file prepared outside Terraform with the `local_file` data source.

```console
$ mkdir motd
$ cd motd
$ echo "Welcome" > motd.txt
```

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

data "local_file" "motd" {
  filename = "${path.module}/motd.txt"
}

output "motd" {
  value = data.local_file.motd.content
}
```

```console
$ terraform apply -auto-approve
data.local_file.motd: Reading...
data.local_file.motd: Read complete after 0s [id=15475108dae528b14d0c4a4493cb19b8b3bf042d]

Changes to Outputs:
  + motd = <<-EOT
        Welcome
    EOT

You can apply this plan to save these new output values to the Terraform state,
without changing any real infrastructure.

Apply complete! Resources: 0 added, 0 changed, 0 destroyed.

Outputs:

motd = <<EOT
Welcome

EOT
```

`data.local_file.motd: Reading...` is the reading of the data source. The contents of the file appear under `Outputs:` at the end of `apply`. If you rewrite the file and run `terraform apply` again, the reading happens again and the new contents are used. A data source is read again at every `plan`.

## When it is read

A data source is read at `plan` time if all its arguments are known at the time of the plan. If its arguments include a value decided after creation, or if a resource it depends on has pending changes, the read is delayed until `apply`. In the plan this appears with the `<=` symbol and `will be read during apply`.

```console
$ cd ..
$ mkdir defer
$ cd defer
```

```hcl
terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

resource "local_file" "src" {
  filename = "${path.module}/src.txt"
  content  = "v1\n"
}

data "local_file" "copy" {
  filename   = "${path.module}/src.txt"
  depends_on = [local_file.src]
}

output "copy" {
  value = data.local_file.copy.content
}
```

```console
$ terraform plan -no-color | grep -E '^  # |^ <= |Plan:|\(depends|\+ copy'
 <= read (data resources)
  # data.local_file.copy will be read during apply
  # (depends on a resource or a module with changes pending)
 <= data "local_file" "copy" {
  # local_file.src will be created
Plan: 1 to add, 0 to change, 0 to destroy.
  + copy = (known after apply)
```

`data.local_file.copy` reads `src.txt`. `src.txt` is created by `local_file.src`, so it does not exist yet. Because `depends_on` makes it known that a change to `local_file.src` is pending, Terraform delays the read until `apply`. When the read is delayed, the results of expressions that use this data source's values are also undecided at the time of the plan. That is why `output` shows `(known after apply)`.

If the resources named in `depends_on` have no pending changes, the data source is read at `plan` time. However, if you write an unneeded `depends_on`, the read of the data source is delayed whenever the resource it depends on has a change, and the plan becomes harder to follow.

## `external`: bring in the result of a program

A data source of the `external` provider runs an external program and brings in its result. The program receives a JSON object on standard input and writes a JSON object, with all values being strings, to standard output. Here, a shell script that uses `jq` builds a greeting.

```console
$ cd ..
$ mkdir ext
$ cd ext
```

```sh
NAME=$(jq -r .name)
jq -n --arg msg "Hello, $NAME" '{message: $msg}'
```

```hcl
terraform {
  required_providers {
    external = {
      source  = "hashicorp/external"
      version = "~> 2.4"
    }
  }
}

data "external" "greet" {
  program = ["sh", "${path.module}/greet.sh"]

  query = {
    name = "Terraform"
  }
}

output "message" {
  value = data.external.greet.result.message
}
```

```console
$ terraform apply -auto-approve | grep -A3 Outputs
Changes to Outputs:
  + message = "Hello, Terraform"

You can apply this plan to save these new output values to the Terraform
--
Outputs:

message = "Hello, Terraform"
```

The value of `query` is passed to the program's standard input as JSON, and the program's output can be taken out as `result`. If the program fails (an exit code other than 0), it is an error.

A data source is run at every `plan`. The external program must give the same result however many times it runs, have no side effects, and finish in a short time. It is not a place to write processing with side effects.

## `http`: fetch over HTTP

A data source of the `http` provider sends a GET request to a URL. The body of the response goes into `response_body`, and the status code into `status_code`. Let's have a local HTTP server return JSON. Put `status.json` in a `www` directory, and in another terminal start a server that serves that directory.

```console
$ cd ..
$ mkdir www
$ echo '{"state":"ok"}' > www/status.json
$ python3 -m http.server 8000 --bind 127.0.0.1 --directory www
```

Create a separate directory to run `terraform` in.

```console
$ mkdir web
$ cd web
```

```hcl
terraform {
  required_providers {
    http = {
      source  = "hashicorp/http"
      version = "~> 3.6"
    }
  }
}

data "http" "status" {
  url = "http://127.0.0.1:8000/status.json"
}

output "code" {
  value = data.http.status.status_code
}

output "state" {
  value = jsondecode(data.http.status.response_body).state
}
```

```console
$ terraform apply -auto-approve | grep -A4 Outputs
Changes to Outputs:
  + code  = 200
  + state = "ok"

You can apply this plan to save these new output values to the Terraform
--
Outputs:

code = 200
state = "ok"
```

When `response_body` is JSON, you can convert it into an object with `jsondecode()` and use it.

## `terraform_remote_state`: read another configuration's output

The `terraform_remote_state` data source reads output values that another Terraform configuration recorded in its state file. It is useful when you split configurations by role into separate working directories and the next configuration uses the result of the previous one.

```console
$ cd ..
$ mkdir producer
$ cd producer
```

```hcl
output "greeting" {
  value = "hello from producer"
}
```

```console
$ terraform apply -auto-approve | grep -A2 Outputs
Changes to Outputs:
  + greeting = "hello from producer"

--
Outputs:

greeting = "hello from producer"
```

The reading side specifies the type of `backend` and the location of the state file. Here we read a local file.

```console
$ cd ..
$ mkdir consumer
$ cd consumer
```

```hcl
data "terraform_remote_state" "producer" {
  backend = "local"

  config = {
    path = "../producer/terraform.tfstate"
  }
}

output "from_producer" {
  value = data.terraform_remote_state.producer.outputs.greeting
}
```

```console
$ terraform apply -auto-approve | grep -A2 Outputs
Changes to Outputs:
  + from_producer = "hello from producer"

--
Outputs:

from_producer = "hello from producer"
```

Only output values (`output`) can be read. Using `terraform_remote_state` requires the reading side to have access to the state file. A state file can also hold sensitive information besides output values, so be careful: the range of people with access widens. If you want to pass only the values you need, there is also a method that writes the resource's attributes out to a store made available for that purpose (such as a parameter store) and reads them with `data`.

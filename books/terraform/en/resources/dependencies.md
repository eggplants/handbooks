# References and dependencies

In what order should resources be created, and in what order deleted? Terraform builds the dependencies between resources from the references in the configuration and decides that order. You do not have to write the order in the configuration.

![A local_file that refers to random_pet is created after random_pet finishes. Resources that do not refer to each other are created at the same time](../images/dependency-graph.svg)

## A reference becomes a dependency

When you write an attribute of another resource in a resource's argument, the side that refers depends on the side that is referred to. The resource that is depended on is created first, and the resource that depends on it is created after. Deletion goes in the reverse order.

```console
$ mkdir graph
$ cd graph
```

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
    local = {
      source  = "hashicorp/local"
      version = "~> 2.9"
    }
  }
}

resource "random_pet" "name" {
  length = 2
}

resource "local_file" "greeting" {
  filename = "${path.module}/greeting.txt"
  content  = "Hello, ${random_pet.name.id}!\n"
}
```

`terraform graph` displays the dependencies. The output is in the DOT language of Graphviz.

```console
$ terraform graph
digraph G {
  rankdir = "RL";
  node [shape = rect, fontname = "sans-serif"];
  "local_file.greeting" [label="local_file.greeting"];
  "random_pet.name" [label="random_pet.name"];
  "local_file.greeting" -> "random_pet.name";
}
```

The arrows point in the direction of "depends on". `"local_file.greeting" -> "random_pet.name"` means that `local_file.greeting` depends on `random_pet.name`. With `-format=mermaid`, it prints in Mermaid format, which you can embed in Markdown.

```console
$ terraform graph -format=mermaid
flowchart LR
  local_file.greeting["local_file.greeting"]
  random_pet.name["random_pet.name"]
  local_file.greeting --> random_pet.name
```

## Run at the same time

Resources with no dependency between them run at the same time. The number that run at once is set by `-parallelism`, and the default is 10. `time_sleep` is a resource that waits for the time you give it. Let's create two resources that each wait 2 seconds.

```hcl
terraform {
  required_providers {
    time = {
      source  = "hashicorp/time"
      version = "~> 0.14"
    }
  }
}

resource "time_sleep" "a" {
  create_duration = "2s"
}

resource "time_sleep" "b" {
  create_duration = "2s"
}
```

```console
$ SECONDS=0; terraform apply -auto-approve | grep complete; echo "${SECONDS} seconds"
time_sleep.b: Creation complete after 2s [id=2026-12-09T21:12:42Z]
time_sleep.a: Creation complete after 2s [id=2026-12-09T21:12:42Z]
Apply complete! Resources: 2 added, 0 changed, 0 destroyed.
2 seconds
```

Both finish in 2 seconds, and the whole run took about 2 seconds. Created one after another, they would have taken 4 seconds. With `-parallelism=1`, the number that run at once becomes 1, and they are created one at a time. First remove what was created with `terraform destroy -auto-approve`, then apply again.

```console
$ SECONDS=0; terraform apply -auto-approve -parallelism=1 | grep complete; echo "${SECONDS} seconds"
time_sleep.a: Creation complete after 2s [id=2026-12-09T21:12:45Z]
time_sleep.b: Creation complete after 2s [id=2026-12-09T21:12:47Z]
Apply complete! Resources: 2 added, 0 changed, 0 destroyed.
4 seconds
```

## `depends_on`: write dependencies that references do not show

Sometimes a resource does not use any attribute of another resource, but you still want to create it only after that resource has finished. An example is waiting for a resource whose configuration takes a while to take effect before creating the next one. In that case, list the addresses of the resources it depends on in `depends_on`.

```hcl
terraform {
  required_providers {
    time = {
      source  = "hashicorp/time"
      version = "~> 0.14"
    }
  }
}

resource "time_sleep" "wait" {
  create_duration = "2s"
}

resource "terraform_data" "after" {
  input = "ready"

  depends_on = [time_sleep.wait]
}
```

```console
$ terraform apply -auto-approve | grep -E 'Creating|Creation complete'
time_sleep.wait: Creating...
time_sleep.wait: Creation complete after 2s [id=2026-12-09T21:12:50Z]
terraform_data.after: Creating...
terraform_data.after: Creation complete after 0s [id=b9692741-a249-d39c-7507-f9311350fd85]
```

`terraform_data.after` starts being created after `time_sleep.wait` has finished being created. `terraform_data.after` does not use any attribute of `time_sleep.wait`, so without `depends_on` the two would be created at the same time.

`depends_on` is the means for cases that references cannot express. If a reference already fixes the order, you do not need `depends_on`, and an unneeded `depends_on` makes the intent of the configuration harder to read. It can also delay the reading of a data source until the time of `apply` ([`data`: read existing information](data.md)).

## When dependencies form a cycle

If `a` depends on `b` and `b` depends on `a`, there is no way to decide which to create first. Terraform treats this as an error.

```hcl
resource "terraform_data" "a" {
  input = terraform_data.b.output
}

resource "terraform_data" "b" {
  input = terraform_data.a.output
}
```

```console
$ terraform validate
╷
│ Error: Cycle:
│   terraform_data.a
│   terraform_data.b
│
│
╵
```

The list of resources in the cycle is shown. Review the references and break the cycle. When it is hard to tell which reference creates the cycle, use `terraform graph -type=plan -draw-cycles`. The edges that form the cycle are printed with a red-line attribute.

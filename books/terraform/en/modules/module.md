# `module`: package a configuration into reusable parts

We will write a module that creates a greeting file and call it with two sets of values.

## Write a module

A module is a directory. Create `modules/greeting/` under the root module and write the input variables, resources, and output values.

```console
$ mkdir modules-demo
$ cd modules-demo
$ mkdir -p modules/greeting
```

```hcl
variable "name" {
  type        = string
  description = "Who to greet"
}

variable "prefix" {
  type    = string
  default = "Hello"
}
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

locals {
  message = "${var.prefix}, ${var.name}!"
}

resource "local_file" "greeting" {
  filename = "${path.root}/out/${var.name}.txt"
  content  = "${local.message}\n"
}
```

```hcl
output "message" {
  value = local.message
}

output "path" {
  value = local_file.greeting.filename
}
```

Inside a module, `path.root` points to the directory of the root module. `path.module` is the directory of that module itself. Here we want to write the files into the `out/` directory of the root module, so we used `path.root`.

## Call a module

The calling side writes a `module` block. The block's label becomes the name of the call. In `source`, write where the module is, and in the other arguments, write the values for the module's input variables.

```hcl
module "alice" {
  source = "./modules/greeting"
  name   = "Alice"
}

module "bob" {
  source = "./modules/greeting"
  name   = "Bob"
  prefix = "Hi"
}

output "messages" {
  value = [module.alice.message, module.bob.message]
}
```

For `prefix`, `alice` omits it and uses the `default`, `"Hello"`, while `bob` passes `"Hi"`. You refer to a module's output value as `module.<call name>.<output name>`.

```console
$ terraform init
Initializing the backend...

Initializing modules...
- bob in modules/greeting
- alice in modules/greeting

Initializing provider plugins...
- Finding hashicorp/local versions matching "~> 2.9"...
- Installing hashicorp/local v2.9.1...
- Installed hashicorp/local v2.9.1 (signed by HashiCorp)

Terraform has created a lock file .terraform.lock.hcl to record the provider
selections it made above. Include this file in your version control repository
so that Terraform can guarantee to make the same selections by default when
you run "terraform init" in the future.

Terraform has been successfully initialized!

You may now begin working with Terraform. Try running "terraform plan" to see
any changes that are required for your infrastructure. All Terraform commands
should now work.

If you ever set or change modules or backend configuration for Terraform,
rerun this command to reinitialize your working directory. If you forget, other
commands will detect it and remind you to do so if necessary.
```

`terraform init` finds the `module` blocks and displays the name of each call and the module's location under `Initializing modules...`. When you rewrite `source` or add a module, run `init` again.

```console
$ terraform apply -auto-approve -no-color | grep -E 'Creation complete|Apply complete'
module.alice.local_file.greeting: Creation complete after 0s [id=4725e3b56967cdc964bc7f1d7ca55b00194888b3]
module.bob.local_file.greeting: Creation complete after 0s [id=39188eabbe41953cb7508e15b1c9177b5cafd73f]
Apply complete! Resources: 2 added, 0 changed, 0 destroyed.
$ ls out
Alice.txt  Bob.txt
```

A resource's address is prefixed with the module call. Check it with `terraform state list`.

```console
$ terraform state list
module.alice.local_file.greeting
module.bob.local_file.greeting
```

`module.alice.local_file.greeting` and `module.bob.local_file.greeting` are resources with the same name in the same module, but they are managed as separate resources.

```console
$ terraform output messages
[
  "Hello, Alice!",
  "Hi, Bob!",
]
$ terraform modules

Modules declared by configuration:
.
├── "alice"[./modules/greeting]
└── "bob"[./modules/greeting]
```

`terraform modules` shows the list of modules the configuration calls, as a tree.

To examine the local values and variables inside a module, give `terraform console` the module with `-scope`.

```console
$ echo 'local.message' | terraform console -scope=module.bob
"Hi, Bob!"
```

## Repeat a call

`count` and `for_each` work in a `module` block too, in the same way as for resources. The key is attached to the address of the call.

```hcl
module "team" {
  source   = "./modules/greeting"
  for_each = toset(["Carol", "Dave"])
  name     = each.key
}

output "paths" {
  value = [for m in module.team : m.path]
}
```

We added a module call, so run `terraform init` again.

```console
$ terraform init -no-color | grep -A3 'Initializing modules'
Initializing modules...
- team in modules/greeting

Initializing provider plugins...
$ terraform plan -no-color | grep -E '^  # |^Plan:'
  # module.alice.local_file.greeting will be destroyed
  # (because local_file.greeting is not in configuration)
  # module.bob.local_file.greeting will be destroyed
  # (because local_file.greeting is not in configuration)
  # module.team["Carol"].local_file.greeting will be created
  # module.team["Dave"].local_file.greeting will be created
Plan: 2 to add, 0 to change, 2 to destroy.
```

We removed the `alice` and `bob` calls, so the two resources are planned for deletion. The two for `team` are created at addresses with keys. Apply, and look at the addresses in the state.

```console
$ terraform apply -auto-approve -no-color | grep -E 'Apply complete'
Apply complete! Resources: 2 added, 0 changed, 2 destroyed.
$ terraform state list
module.team["Carol"].local_file.greeting
module.team["Dave"].local_file.greeting
```

## Pass providers

By default, the resources inside a module use the configuration of the provider with the same name in the root module. To make them use an aliased configuration (`alias`), map the provider name inside the module to the caller's configuration with the `providers` argument. The next example assumes that the caller has `provider "local" { alias = "second" }`.

```hcl
module "greeting" {
  source = "./modules/greeting"
  name   = "Eve"

  providers = {
    local = local.second
  }
}
```

Do not write a `provider` block inside a module you plan to reuse. The root module on the calling side decides the provider configuration. Writing it inside the module makes the module harder to use, for example by making it impossible to call it with `count` or `for_each`.

## `depends_on` and output values

You can write `depends_on` on a whole module too. All the resources inside the module wait for changes in what it depends on. If what it depends on has pending changes, the reading of data sources inside the module is also delayed until `apply` ([`data`: read existing information](../resources/data.md)). Express the dependencies you need through references to input variables and output values.

Only output values can pass the attributes of resources inside a module to the caller. The caller cannot refer directly to resources inside the module.

```console
$ echo 'module.team["Carol"].local_file.greeting.filename' | terraform console
╷
│ Error: Unsupported attribute
│
│   on <console-input> line 1:
│   (source code not available)
│
│ This object does not have an attribute named "local_file".
╵
```

Referring directly to a resource inside a module, as in `module.team["Carol"].local_file...`, is an error.

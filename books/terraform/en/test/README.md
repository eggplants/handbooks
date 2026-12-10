# `terraform test`: test a configuration

After you change a configuration, you may want to check that the values are what you expect and that invalid input is rejected. Instead of reading the output of `terraform plan` by eye, you can prepare a file that states your expectations and have `terraform test` check them.

You write tests in files with the extension `.tftest.hcl` (`.tftest.json` when you write them in JSON). Terraform looks for these files in the root directory of the configuration and in the `tests` directory. Inside a file, you line up `run` blocks. A `run` block is one step of a test.

## Prepare the configuration to test

We use a configuration that builds a name from the input variable `env`. We gave `env` a `validation` that requires it to be non-empty.

```console
$ mkdir test-demo
$ cd test-demo
$ mkdir tests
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

variable "env" {
  type = string

  validation {
    condition     = length(var.env) > 0
    error_message = "env must not be empty."
  }
}

locals {
  name = "app-${var.env}"
}

resource "terraform_data" "app" {
  input = local.name
}

resource "random_pet" "pet" {}

output "name" {
  value = local.name
}

output "pet" {
  value = random_pet.pet.id
}
```

## The first test

We write three tests.

```hcl
variables {
  env = "dev"
}

run "name_is_built_from_env" {
  command = plan

  assert {
    condition     = output.name == "app-dev"
    error_message = "name must be app-<env>"
  }
}

run "app_input_is_the_name" {
  assert {
    condition     = terraform_data.app.output == "app-dev"
    error_message = "unexpected output"
  }
}

run "empty_env_is_rejected" {
  command = plan

  variables {
    env = ""
  }

  expect_failures = [var.env]
}
```

The `variables` block at the top of the file holds variable values common to all `run` blocks. A `variables` block inside a `run` block overrides the values for that `run` only.

`command` is `plan` or `apply`, and it defaults to `apply` when omitted. A `run` with `plan` only makes a plan. A `run` with `apply` actually creates the resources.

If the `condition` of an `assert` block is `true`, the check passes. If it is `false`, the `error_message` is reported as a failure.

`expect_failures` says "this check is expected to fail". Here it expects the `validation` of `var.env` to fail. If the failure happens, the test passes.

```console
$ terraform test -no-color
tests/main.tftest.hcl... in progress
  run "name_is_built_from_env"... pass
  run "app_input_is_the_name"... pass
  run "empty_env_is_rejected"... pass
tests/main.tftest.hcl... tearing down
tests/main.tftest.hcl... pass

Success! 3 passed, 0 failed.
```

The three `run` blocks ran in order. The final `tearing down` is the stage where the resources created by the `run` blocks with `apply` are deleted.

`terraform test` does not leave state in the directory.

```console
$ ls
main.tf  tests
```

## When a test fails

Let's make the expected value wrong on purpose and see how a failure looks. We add one more test file and run only that file with `-filter`. Without `-filter`, `terraform test` runs every test file in the root directory and in `tests`.

```hcl
variables {
  env = "dev"
}

run "name_is_built_from_env" {
  command = plan

  assert {
    condition     = output.name == "app-prod"
    error_message = "name must be app-<env>"
  }
}
```

```console
$ terraform test -filter=tests/fail.tftest.hcl -no-color
tests/fail.tftest.hcl... in progress
  run "name_is_built_from_env"... fail

Error: Test assertion failed

  on tests/fail.tftest.hcl line 9, in run "name_is_built_from_env":
   9:     condition     = output.name == "app-prod"
    ├────────────────
    │ Diff:
    │ --- actual
    │ +++ expected
    │ - "app-dev"
    │ + "app-prod"


name must be app-<env>
tests/fail.tftest.hcl... tearing down
tests/fail.tftest.hcl... fail

Failure! 0 passed, 1 failed.
```

The message shows which `condition` failed. With `==` in a `condition`, the left side appears as `actual` and the right side as `expected` in `Diff`. In this example the left side is the actual value, so `actual` is the actual value and `expected` is the value you expected. With a function such as `contains()` in a `condition`, there is no `Diff`. When there is a failure, the exit code is non-zero.

```console
$ terraform test -filter=tests/fail.tftest.hcl -no-color > /dev/null 2>&1; echo $?
1
```

## What cannot be checked at the plan stage

In a `run` with `command = plan`, you cannot use a value that is not decided until after `apply` in a `condition`. The `id` of `random_pet` is not known until it is actually created.

```hcl
variables {
  env = "dev"
}

run "unknown_in_plan" {
  command = plan

  assert {
    condition     = output.pet == "x"
    error_message = "pet"
  }
}
```

```console
$ terraform test -filter=tests/unknown.tftest.hcl -no-color | sed -n '/^Error/,/^tests/p'

Error: Unknown condition value

  on tests/unknown.tftest.hcl line 9, in run "unknown_in_plan":
   9:     condition     = output.pet == "x"
    ├────────────────
    │ output.pet is a string

Condition expression could not be evaluated at this time. This means you have
executed a `run` block with `command = plan` and one of the values your
condition depended on is not known until after the plan has been applied.
Either remove this value from your condition, or execute an `apply` command
from this `run` block. Alternatively, if there is an override for this value,
you can make it available during the plan phase by setting `override_during =
plan` in the `override_` block.
```

The message points to what to do: remove that value from the `condition`, or check it in a `run` block with `apply`. It also says that an overridden value (an `override_` block, covered in the next section) can be used from the plan stage if you add `override_during = plan`.

## Test without creating the real thing

By default, `terraform test` actually creates resources. With a configuration that calls a provider's API, the real things are created and deleted on every test. To check only how the configuration is assembled without creating the real thing, use a **mock**.

A `mock_provider` block swaps a provider for a fake. A fake provider does nothing to the real world even when it "creates" resources. For attributes that are computed, `defaults` of `mock_resource` supplies the values.

```hcl
variables {
  env = "dev"
}

mock_provider "random" {
  mock_resource "random_pet" {
    defaults = {
      id = "mocked-pet"
    }
  }
}

run "pet_comes_from_the_mock" {
  assert {
    condition     = output.pet == "mocked-pet"
    error_message = "the mock was not used"
  }
}
```

```console
$ terraform test -filter=tests/mock.tftest.hcl -no-color
tests/mock.tftest.hcl... in progress
  run "pet_comes_from_the_mock"... pass
tests/mock.tftest.hcl... tearing down
tests/mock.tftest.hcl... pass

Success! 1 passed, 0 failed.
```

Even in a `run` block with `apply`, the `id` became the mock's value.

To override just a specific resource instead of a whole provider, use `override_resource`. Write the resource's address in `target` and the values you want to fix in `values`.

```hcl
variables {
  env = "dev"
}

override_resource {
  target = random_pet.pet
  values = {
    id = "fixed-pet"
  }
}

run "pet_is_fixed" {
  assert {
    condition     = output.pet == "fixed-pet"
    error_message = "not fixed"
  }
}
```

```console
$ terraform test -filter=tests/override.tftest.hcl -no-color
tests/override.tftest.hcl... in progress
  run "pet_is_fixed"... pass
tests/override.tftest.hcl... tearing down
tests/override.tftest.hcl... pass

Success! 1 passed, 0 failed.
```

`override_data` and `override_module` also override data sources and modules. `override_data` takes `values`, and `override_module` takes the output values to fix in `outputs`.

## Options

These are the main options of `terraform test`.

| Option | What it does |
|---|---|
| `-filter=FILE` | Runs only the specified test files. Can be given several times. Write the path relative to the root of the configuration. If no file matches, you get only a warning and the run succeeds |
| `-verbose` | Shows the plan or state for each `run` |
| `-json` | Prints progress as JSON, one object per line |
| `-junit-xml=PATH` | Saves a report in JUnit XML format to a file |
| `-test-directory=PATH` | Names the directory to search for test files instead of `tests` (a relative path only). The root directory is always searched too |
| `-var`, `-var-file` | Passes variable values |
| `-parallelism=n` | The number of operations run at once within one `run` |

```console
$ terraform test -filter=tests/main.tftest.hcl -junit-xml=report.xml -no-color > /dev/null
$ cat report.xml
<?xml version="1.0" encoding="UTF-8"?><testsuites>
  <testsuite name="tests/main.tftest.hcl" tests="3" skipped="0" failures="0" errors="0">
    <testcase name="name_is_built_from_env" classname="tests/main.tftest.hcl" time="0.091418138" timestamp="2026-12-09T22:01:40Z"></testcase>
    <testcase name="app_input_is_the_name" classname="tests/main.tftest.hcl" time="0.088098535" timestamp="2026-12-09T22:01:40Z"></testcase>
    <testcase name="empty_env_is_rejected" classname="tests/main.tftest.hcl" time="0.056112298" timestamp="2026-12-09T22:01:40Z"></testcase>
  </testsuite>
</testsuites>
```

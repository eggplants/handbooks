# `usage`: accept arguments and flags

The simplest way to pass arguments to a task was to let them be appended to the end of the command. But some arguments, such as the deploy target, should accept only certain values. You end up writing a shell script that checks `$1` yourself, and you rarely have the energy left for help text and completion as well.

A mise task can carry the definitions of its arguments and flags as `usage`. With the definitions, mise validates the arguments, builds `--help`, and passes the values to the task as environment variables.

## Writing `usage` in a TOML task

```toml
[tasks.deploy]
description = "Deploy to an environment"
usage = '''
arg "<target>" help="Where to deploy" {
  choices "staging" "production"
}
flag "--dry-run" help="Print what would happen"
'''
run = 'echo "deploying to $usage_target (dry_run=${usage_dry_run:-false})"'
```

The contents of `usage` are not TOML but definitions written in a format called KDL. `arg` stands for a positional argument and `flag` for a flag.

```console
$ mise run deploy staging --dry-run
[deploy] $ echo "deploying to $usage_target (dry_run=${usage_dry_run:-false})"
deploying to staging (dry_run=true)
```

## Values go into environment variables that start with `usage_`

The values of arguments and flags are passed to the task as environment variables named `usage_<name>`. A `-` in the name becomes `_`, so `--dry-run` becomes `usage_dry_run`.

- A flag that takes no value becomes `true` when it is given. If it is not given, the variable is not set. That is why the example above writes `${usage_dry_run:-false}`.
- For an optional argument, the variable is not set when the argument is omitted.

Because they are environment variables, a file task written in a language other than bash can read them the same way.

## Validation and help

If you pass a value that is not in `choices`, the task does not run and an error occurs.

```console
$ mise run deploy dev
mise ERROR failed to validate task deploy
mise ERROR Invalid choice for arg target: dev, expected one of staging, production
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

`--help` is generated from the definitions.

```console
$ mise run deploy --help
Deploy to an environment

Usage: deploy [--dry-run] <target>

Arguments:
  <target>  Where to deploy
            [possible values: staging, production]

Flags:
      --dry-run  Print what would happen
  -h, --help     Print help

```

If you have shell completion installed, flags and `choices` values are completed after the task name.

## Writing it in `#USAGE` in file tasks

In a file task, you write the same definitions in comments that start with `#USAGE`, one per line. The `greet` in [File tasks: turn a script into a task](file.md) had the following two lines.

```sh
#USAGE arg "<name>" help="Who to greet"
#USAGE flag "-s --shout" help="Upper-case the greeting"
```

```console
$ mise run greet --shout alice
[greet] $ ~/src/hello/mise-tasks/greet --shout alice
HELLO, ALICE!
$ mise run greet
mise ERROR failed to validate task greet
mise ERROR Missing required arg: <name>
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

If you omit a required argument, an error occurs before the script runs. You do not need to count arguments inside the script.

## How to write definitions

The commonly used forms are summarized below.

| Definition | Meaning |
|---|---|
| `arg "<name>"` | A required positional argument |
| `arg "[name]"` | An optional positional argument |
| `arg "<files>" var=#true` | An argument that collects one or more values |
| `flag "-v --verbose"` | A flag that takes no value. List the short and long forms |
| `flag "--region <region>"` | A flag that takes a value |
| `default="us-east-1"` | The value used when it is omitted |
| `env="AWS_REGION"` | If it is not given, use the value of this environment variable |
| `help="..."` | The description shown in help |

Write `default` and `env` after `arg` or `flag` on the same line, as in `flag "--region <region>" default="us-east-1" env="AWS_REGION"`. Write `choices` inside curly braces.

Values received with `var=#true` are passed as a single string with shell quoting, as in `a 'b c'`.

## When you do not write `usage`

In a task without `usage`, the arguments after the task name are appended as they are to the end of the command. This is enough for arguments that are simply passed through, such as file names for a test runner.

In a task with `usage`, the values are passed as environment variables and are not appended to the end of the command. That is why the `run` of `deploy` above uses `$usage_target` itself.

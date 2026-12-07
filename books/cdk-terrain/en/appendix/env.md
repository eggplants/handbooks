# Environment variables

A list of the environment variables that `cdktn` reads, and the ones that `cdktn` passes to the application and to Terraform.

## Variables you set for `cdktn`

| Variable | Contents |
|---|---|
| `CDKTF_<option name>` | The value of a command option. Write the option name in uppercase and turn `-` into `_` (`--output` is `CDKTF_OUTPUT`, and `--outputs-file` is `CDKTF_OUTPUTS_FILE`) |
| `TERRAFORM_BINARY_NAME` | The Terraform or OpenTofu command to call. It takes priority right after `--binary` ([Switch between OpenTofu and Terraform](../recipes/engines.md)) |
| `TF_VAR_<name>` | The value of a Terraform variable. Terraform reads it directly ([`--var` / `--var-file`: pass variables](../deploy/variables.md)) |
| `SYNTH_HCL_OUTPUT` | With `true` or `1`, synthesis writes HCL ([`--hcl`: write HCL](../synth/hcl.md)) |
| `TF_PLUGIN_CACHE_DIR` | Where the provider cache goes. If unset, `cdktn` creates `~/.terraform.d/plugin-cache` and sets it |
| `CDKTF_DISABLE_PLUGIN_CACHE_ENV` | If set, `cdktn` does not set `TF_PLUGIN_CACHE_DIR` |
| `CDKTF_LOG_LEVEL` | The log level. The default is `INFO` |
| `CDKTF_LOG_FILE_DIRECTORY` | If you specify an existing directory, it writes `cdktf.log` there at the `debug` level |
| `CDKTF_HOME` | The directory where `cdktn` puts `config.json`, which saves the user's identifier. The default is `~/.cdktf` |
| `CHECKPOINT_DISABLE` | If set, usage telemetry is not sent |
| `DISABLE_VERSION_CHECK` | If set, the check for a new version is not done |
| `CI` | If set, `cdktn init` does not ask the questions about the target CLI, an existing Terraform project, crash reports, usage telemetry, and providers |
| `CDKTF_CONTINUE_SYNTH_ON_ERROR_ANNOTATIONS` | If set, synthesis continues even when there are error annotations |

The check for a new version runs once a day. When a new version exists, a line like the following appears at the top of the output of `cdktn` commands.

```text
Newer version of CDK Terrain is available [0.25.2] - Upgrade recommended
```

## Variables `cdktn` passes

| Variable | Passed to | Contents |
|---|---|---|
| `CDKTF_OUTDIR` | The application | Where synthesis writes (the value of `output`) |
| `CDKTF_CONTEXT_JSON` | The application | The `context` of `cdktf.json`, as a JSON string |
| `CDKTF_TARGET_STACK_ID` | The application | The stack to synthesize. The application's `App` reads it |
| `SYNTH_HCL_OUTPUT` | The application | Whether `--hcl` was given (`true` or `false`) |
| `NODE_ENV` | Child processes | `production` if unset. The `npm install` that `cdktn provider add` calls inherits it |
| `TF_APPEND_USER_AGENT` | Terraform, OpenTofu | `cdktn/<version> (+https://github.com/open-constructs/cdk-terrain)` |

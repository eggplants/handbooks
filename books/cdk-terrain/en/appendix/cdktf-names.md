# Names compared with CDKTF

When you move from CDKTF to `cdktn`, some names change and some stay the same. The package and command names change. The configuration file, the environment variables, and the logical IDs of resources stay ([Migrate from CDKTF](../recipes/migrate-from-cdktf.md)).

## What changes

| Item | CDKTF | CDKTN |
|---|---|---|
| Command | `cdktf` | `cdktn` |
| npm package of the CLI | `cdktf-cli` | `cdktn-cli` |
| npm package of the library | `cdktf` | `cdktn` |
| Prebuilt providers | `@cdktf/provider-*` | `@cdktn/provider-*` |
| TypeScript `import` | `from "cdktf"` | `from "cdktn"` |
| The version option of `cdktn init` | `--cdktf-version` | `--cdktn-version` (`--cdktf-version` also works, as a deprecated alias) |

## What stays the same

| Item | Name |
|---|---|
| Configuration file | `cdktf.json` |
| Output of synthesis | `cdktf.out/` |
| Log file | `cdktf.log` |
| Prefix of environment variables | `CDKTF_` |
| Directory for the user's identifier | `~/.cdktf` |
| Logical IDs of resources | They do not change. You can keep using the state as it is |

The names of classes in the project code (`App`, `TerraformStack`, `TerraformVariable`, and so on) are also the same as in CDKTF.

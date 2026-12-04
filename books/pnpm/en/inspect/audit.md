# `pnpm audit`: find vulnerable dependencies

Run `pnpm audit` in a project that has `optimist` 0.6.1, a package that parses command-line arguments. `pnpm audit` sends the versions of the installed packages to the registry and checks them against reported vulnerability advisories.

```console
$ pnpm audit
┌─────────────────────┬───────────────────────────────────────────────────┐
│ critical            │ Prototype Pollution in minimist                   │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Package             │ minimist                                          │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Vulnerable versions │ <0.2.4                                            │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Patched versions    │ >=0.2.4                                           │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Paths               │ .>optimist>minimist                               │
├─────────────────────┼───────────────────────────────────────────────────┤
│ More info           │ https://github.com/advisories/GHSA-xvch-5gv4-984h │
└─────────────────────┴───────────────────────────────────────────────────┘
┌─────────────────────┬───────────────────────────────────────────────────┐
│ moderate            │ Prototype Pollution in minimist                   │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Package             │ minimist                                          │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Vulnerable versions │ <0.2.1                                            │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Patched versions    │ >=0.2.1                                           │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Paths               │ .>optimist>minimist                               │
├─────────────────────┼───────────────────────────────────────────────────┤
│ More info           │ https://github.com/advisories/GHSA-vh95-rmgr-6w4m │
└─────────────────────┴───────────────────────────────────────────────────┘
2 vulnerabilities found
Severity: 1 moderate | 1 critical
```

The vulnerable package is not `optimist` itself but its dependency `minimist`. `.>optimist>minimist` under `Paths` means the path from the project (`.`) through `optimist` to `minimist`. `pnpm why` shows the same thing.

```console
$ pnpm why minimist
minimist@0.0.10
└─┬ optimist@0.6.1
  └── hello@1.0.0 (dependencies)

Found 1 version of minimist
```

## Fixing a transitive dependency: `--fix`

For a direct dependency, you can update to the fixed version with `pnpm update`. A transitive dependency does not move up unless the dependency in between (here, `optimist`) widens its range. `optimist` 0.6.1 asks for `minimist` as `~0.0.1`, so `pnpm update` cannot move it from 0.0.10.

`pnpm audit --fix` writes into `pnpm-workspace.yaml` an `overrides` entry that replaces the vulnerable version with a fixed one.

```console
$ pnpm audit --fix
1 overrides were added to pnpm-workspace.yaml to fix vulnerabilities.
Run "pnpm install" to apply the fixes.

The added overrides:
{
  "minimist@<0.2.4": "^0.2.4"
}
$ cat pnpm-workspace.yaml
overrides:
  minimist@<0.2.4: ^0.2.4
```

`minimist@<0.2.4: ^0.2.4` means "when something asks for a `minimist` older than 0.2.4, install `^0.2.4` instead". Once you apply it with `pnpm install`, the advisories disappear.

```console
$ pnpm install
✓ Lockfile passes supply-chain policies (verified 475ms ago)
Packages: +2 -1
++-
Progress: resolved 2, reused 11, downloaded 1, added 2, done
Done in 79ms using pnpm v12.23.0
$ pnpm audit
No known vulnerabilities found
$ pnpm why minimist
minimist@0.2.4
└─┬ optimist@0.6.1
  └── hello@1.0.0 (dependencies)

Found 1 version of minimist
```

**`overrides` ignores the range that a dependency asked for and replaces the version.** pnpm does not check whether `optimist` works with `minimist` 0.2.4. Run your tests to find out before you commit. [`overrides`: replace a dependency's version](../fix/overrides.md) explains how to write `overrides`.

With `--fix=update`, pnpm does not write `overrides` and instead raises the vulnerable package in the lockfile to a fixed version within the range. If a fixed version exists within the range of the dependency in between, this is enough.

## Narrowing and ignoring advisories

`pnpm audit` exits with code 1 if there is even one advisory. If you want CI to care only about `high` and above, add `--audit-level high` or write it in `pnpm-workspace.yaml`.

```yaml
audit:
  level: high
  ignore:
    - GHSA-vh95-rmgr-6w4m
```

List under `ignore` the IDs of advisories that you have judged irrelevant to the project (the part that starts with `GHSA-` at the end of the `More info` URL). Running `pnpm audit --ignore <ID>` adds to this list.

| Option | Description |
|---|---|
| `--audit-level <severity>` | Shows only this severity (`low`, `moderate`, `high`, `critical`) and above |
| `--fix` | Writes `overrides` that replace vulnerable versions with fixed ones |
| `--fix=update` | Raises to a fixed version within the lockfile |
| `--prod`, `-P` / `--dev`, `-D` | Checks only `dependencies` and the like / only `devDependencies` |
| `--json` | Prints JSON |
| `--ignore <ID>` | Adds the advisory to the list of ignored ones |

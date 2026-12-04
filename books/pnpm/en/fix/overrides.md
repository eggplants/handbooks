# `overrides`: replace a dependency's version

`overrides` replaces the version of a package that is requested anywhere in the dependency tree with the one you specify, whatever the dependency says in its `package.json`. Write it in `pnpm-workspace.yaml`.

```console
$ cat pnpm-workspace.yaml
overrides:
  ms: 2.1.2
$ pnpm install
✓ Lockfile passes supply-chain policies (verified 39s ago)
Packages: +2 -1
++-
Progress: resolved 2, reused 3, downloaded 1, added 2, done
Done in 78ms using pnpm v12.23.0
$ pnpm why ms
ms@2.1.2
└─┬ debug@4.4.3
  └── hello@1.0.0 (dependencies)

Found 1 version of ms
```

`debug` asks for `ms` at `^2.1.3`, but `overrides` wins, so 2.1.2, which is outside the range, was installed. `overrides` replaces the version without checking the range the dependency asked for. You have to check for yourself whether the dependency works with the replaced version.

The `overrides` in use are also recorded in the lockfile.

```console
$ grep -A3 "^overrides" pnpm-lock.yaml
overrides:
  ms: 2.1.2

importers:
```

## Syntax

The key selects what to replace and where.

```yaml
overrides:
  # Every foo becomes ^1.0.0
  foo: ^1.0.0
  # Only a bar requested as 2.1.0 or later but below 3 becomes 3.0.0
  "bar@^2.1.0": 3.0.0
  # Only the zoo that qar 1.x depends on becomes 2
  "qar@1>zoo": "2"
  # quux is replaced with a different package
  quux: "npm:@acme/quux@^1.0.0"
  # The bar that foo 1.0.0 depends on is removed
  "foo@1.0.0>bar": "-"
```

| Key form | Target |
|---|---|
| `<name>` | The package with that name, wherever it is in the tree |
| `<name>@<range>` | Only what was requested with that range |
| `<parent>><name>` | Only what the parent package requested directly |

Writing `-` as the value removes that dependency. Use it when you want to drop a large dependency that exists for a feature you do not use.

**`overrides` takes effect without checking the dependency, so do not make the range too broad.** For a vulnerability fix, select only the problematic versions, as in the `"minimist@<0.2.4": ^0.2.4` that `pnpm audit --fix` writes ([`pnpm audit`: find vulnerable dependencies](../inspect/audit.md)).

## When a transitive dependency uses Git

[Version specifiers and package sources](../deps/specs.md) showed an example in which the installation stops because a transitive dependency uses a Git URL. That was the case where `exotic` depends on `"debug": "github:debug-js/debug#4.4.3"`. If you replace only the `debug` of `exotic` with a registry version, the installation succeeds.

```console
$ cat pnpm-workspace.yaml
overrides:
  "exotic>debug": "^4.4.3"
$ pnpm add file:../exotic
✓ Lockfile passes supply-chain policies (verified 39s ago)
Packages: +1
+
Progress: resolved 1, reused 9, downloaded 0, added 1, done

dependencies:
+ exotic file:../exotic(supports-color@7.2.0)

Done in 17ms using pnpm v12.23.0
$ pnpm why debug
debug@4.4.3
├─┬ exotic
│ └── hello@1.0.0 (dependencies)
└── hello@1.0.0 (dependencies)

Found 1 version of debug
```

## Combining with catalogs

If your workspace uses a catalog, you can write `catalog:` as the value in `overrides`. You can align the version of a transitive dependency with the same catalog range that the project's own dependency uses.

```yaml
catalog:
  debug: ^4.4.3
overrides:
  debug: "catalog:"
```

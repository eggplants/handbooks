# `catalog:`: set versions in one place

`@acme/cli` and `@acme/web` both use `debug` at `^4.4.3`. They match now, but if you raise only one of them, two versions end up in the workspace. Once you have more than ten projects, even keeping track of which one uses which version becomes a chore.

A catalog is a mechanism where you write the version range of a dependency once in `pnpm-workspace.yaml`, and each project's `package.json` refers to it with `catalog:`.

![The range of debug is written once in the catalog in pnpm-workspace.yaml, and each project refers to it with catalog:](../images/catalogs.svg)

## Moving current dependencies into the catalog

`pnpm catalog migrate` moves dependencies that are written with the same range in every project into the catalog.

```console
$ pnpm catalog migrate
Moved 1 dependency to the default catalog. Run `pnpm install` to update the lockfile.
$ cat pnpm-workspace.yaml
packages:
  - packages/*
  - apps/*
catalog:
  debug: ^4.4.3
$ git diff apps/web/package.json
diff --git a/apps/web/package.json b/apps/web/package.json
index b673cea..9bacca9 100644
--- a/apps/web/package.json
+++ b/apps/web/package.json
@@ -10,6 +10,6 @@
   },
   "dependencies": {
     "@acme/greet": "workspace:*",
-    "debug": "^4.4.3"
+    "debug": "catalog:"
   }
 }
```

Dependencies whose ranges differ between projects are not moved; they are only listed. You decide whether to make them match. This command does not change the lockfile, so run `pnpm install` at the end.

## Adding while writing to the catalog

If you add `--save-catalog` when adding a new dependency, the range is written to the catalog and `package.json` gets `catalog:`.

```console
$ pnpm --filter @acme/cli add --save-catalog picocolors
✓ Lockfile passes supply-chain policies (verified 5s ago)
Packages: +1
+
Progress: resolved 1, reused 1, downloaded 0, added 1, done

dependencies:
+ picocolors 1.1.1  apps/cli

Done in 16ms using pnpm v12.23.0
$ cat pnpm-workspace.yaml
packages:
  - packages/*
  - apps/*
catalog:
  debug: ^4.4.3
  picocolors: ^1.1.1
$ grep picocolors apps/cli/package.json
    "picocolors": "catalog:"
```

When you raise a version with `pnpm update`, the `catalog:` in `package.json` stays as it is and the range in the catalog is rewritten. You can raise `debug` in every project at once, and no diff appears in the individual `package.json` files.

## Named catalogs

When you want two ranges of the same dependency side by side, for example during a migration between major versions, write named catalogs under `catalogs`.

```yaml
catalog:
  react: ^19.0.0
catalogs:
  react18:
    react: ^18.3.1
```

In `package.json`, refer to one by name, as in `"react": "catalog:react18"`. A `catalog:` without a name points to the default catalog written under `catalog`.

## When you publish

`pnpm pack` and `pnpm publish` rewrite `catalog:` to the range in the catalog before creating the package. `"debug": "catalog:"` becomes `"debug": "^4.4.3"`, so people outside the workspace can install the published package as it is.

Catalogs also work with `pnx`. `pnx shx@catalog:` runs `shx` at the range written in the catalog.

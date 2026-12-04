# `pnpm remove`: remove a dependency

Remove a dependency you no longer use with `pnpm remove`. It deletes the dependency from `package.json` and the lockfile and removes it from `node_modules`. The aliases `rm`, `uninstall`, and `un` also work.

```console
$ pnpm remove chalk
✓ Lockfile passes supply-chain policies (verified 11s ago)
Packages: -4
----
Progress: resolved 0, reused 3, downloaded 0, added 0, done

dependencies:
- chalk 4.1.0

Done in 13ms using pnpm v12.23.0
$ git diff -U0 package.json
diff --git a/package.json b/package.json
index 1269602..8bb5029 100644
--- a/package.json
+++ b/package.json
@@ -24 +23,0 @@
-    "chalk": "^4.1.0",
```

Dependencies that only `chalk` used are removed from `node_modules` along with it. Whichever field it is written in (`dependencies`, `devDependencies`, or any other), you can remove a dependency by name alone.

If you pass a name that is not in `package.json`, pnpm reports an error and lists the dependencies that can be removed.

```console
$ pnpm remove nosuch
Error: ERR_PNPM_CANNOT_REMOVE_MISSING_DEPS

  × removing a package
  ╰─▶ Cannot remove 'nosuch': no such dependency found
  help: Available dependencies: prettier, debug
```

## Removing several at once with patterns

Names can be patterns that use `*`, and a leading `!` excludes. In a project that has `@types/node` and `@types/debug` in `devDependencies`, you remove every `@types/*` package except `@types/node` as follows. Put the patterns in quotes so that the shell does not interpret them.

```console
$ pnpm remove "@types/*" "!@types/node"
? Verifying lockfile against supply-chain policies (0/11 entries)...
✓ Lockfile passes supply-chain policies (11/11 entries in 75ms)
Lockfile is up to date, resolution step is skipped
Packages: -2
--

devDependencies:
- @types/debug 4.1.13

Done in 88ms using pnpm v12.23.0
$ grep -A4 devDependencies package.json
  "devDependencies": {
    "@types/node": "^26.6.10",
    "prettier": "^3.10.1"
  }
}
```

The packages are not removed from the store. To delete packages that no project uses anymore from the store, run `pnpm store prune` ([The store and hard links](../node-modules/store.md)).

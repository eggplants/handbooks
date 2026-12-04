# `pnpm patch`: patch a dependency

`ms` can parse `"2 weeks"` but not `"1 fortnight"` (2 weeks). You have sent a fix upstream, but you cannot wait for it to be released. Editing the files in `node_modules` directly is not an option, because it damages the store and the edit disappears at every install ([The store and hard links](../node-modules/store.md)). `pnpm patch` keeps your changes to a dependency in the repository as a patch file and applies it at every install.

```console
$ node days.mjs
undefined
```

## Preparing a place to edit

If you pass a package and a version to `pnpm patch`, it extracts that package into a place where you can edit it.

```console
$ pnpm patch ms@2.1.3
../../../../../../../..                  | Progress: resolved 0, reused 1, downloaded 0, added 0
Patch: You can now edit the package at:

  /home/alice/work/hello/node_modules/.pnpm_patches/ms@2.1.3

To commit your changes, run:

  pnpm patch-commit '/home/alice/work/hello/node_modules/.pnpm_patches/ms@2.1.3'
```

Edit the `index.js` in the printed directory with your usual editor. In this example, `fortnights?` was added to the regular expression for units, and the calculation for `fortnight` was added.

## Turning it into a patch and applying it

When you have finished editing, pass the directory to `pnpm patch-commit`.

```console
$ pnpm patch-commit node_modules/.pnpm_patches/ms@2.1.3
../../../../../../../..                  | Progress: resolved 0, reused 1, downloaded 0, added 0
✓ Lockfile passes supply-chain policies (verified 11s ago)
Packages: +2 -1
++-
Progress: resolved 2, reused 4, downloaded 0, added 2, done
Done in 24ms using pnpm v12.23.0
$ cat pnpm-workspace.yaml
patchedDependencies:
  ms@2.1.3: patches/ms@2.1.3.patch
$ node days.mjs
1209600000
```

pnpm wrote the difference from the original package to `patches/ms@2.1.3.patch`, registered it in `patchedDependencies` in `pnpm-workspace.yaml`, and installed the patched package again. The patch has the form of an ordinary diff.

```console
$ cat patches/ms@2.1.3.patch
diff --git a/index.js b/index.js
index ea734fb73820316ed1c0f6a2f6e96dce0e3eb6f0..653852b86dad5e5a6f660de3062812114a0b563c 100644
--- a/index.js
+++ b/index.js
@@ -50,7 +50,7 @@ function parse(str) {
   if (str.length > 100) {
     return;
   }
-  var match = /^(-?(?:\d+)?\.?\d+) *(milliseconds?|msecs?|ms|seconds?|secs?|s|minutes?|mins?|m|hours?|hrs?|h|days?|d|weeks?|w|years?|yrs?|y)?$/i.exec(
+  var match = /^(-?(?:\d+)?\.?\d+) *(milliseconds?|msecs?|ms|seconds?|secs?|s|minutes?|mins?|m|hours?|hrs?|h|days?|d|weeks?|w|fortnights?|years?|yrs?|y)?$/i.exec(
     str
   );
   if (!match) {
@@ -65,6 +65,9 @@ function parse(str) {
     case 'yr':
     case 'y':
       return n * y;
+    case 'fortnights':
+    case 'fortnight':
+      return n * w * 2;
     case 'weeks':
     case 'week':
     case 'w':
```

If you commit the `patches` directory, `pnpm-workspace.yaml`, and the lockfile, the same patch is applied by other people's `pnpm install` too.

The patch is applied to `ms@2.1.3` wherever it is in the dependency tree. In this example, the `ms` that `debug` uses has been rewritten as well.

## Revising and removing a patch

To revise the patch, run `pnpm patch ms@2.1.3` again. The extracted directory contains the files with the current patch applied. If you want to start from a clean state, add `--ignore-existing`.

When you no longer need the patch, remove it with `pnpm patch-remove ms@2.1.3`. The patch file and the entry in `patchedDependencies` are deleted.

The keys of `patchedDependencies` include the version, so if you change `ms` to a different version, the patch no longer applies. **If a patch that has nothing to apply to remains, the installation fails.** The following example is what happens when `overrides` sets `ms` to 2.1.2.

```console
$ pnpm install
✓ Lockfile passes supply-chain policies (verified 29ms ago)
Error: ERR_PNPM_UNUSED_PATCH

  × installing dependencies
  ╰─▶ The following patches were not used: ms@2.1.3
  help: Either remove them from "patchedDependencies" or update them to match packages in your dependencies.
```

Check whether the new version needs the same fix. If it does, recreate the patch; if it does not, remove it with `pnpm patch-remove`.

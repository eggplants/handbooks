# Fixing dependencies

A vulnerability turns up in a transitive dependency, but the dependency in between is unlikely to be updated any time soon. A dependency has a bug, and the fix has to wait for its next release. A dependency forgot to declare one of its own dependencies in its `package.json`. In each case the problem is in the dependency, not in your own code.

When the situation does not justify forking the package and publishing it again, pnpm provides three ways to fix a dependency from the project's side. All of them are written in `pnpm-workspace.yaml`, are reflected in the lockfile, and take effect in the same way for anyone else who clones the repository.

![overrides replaces the version that a dependency asks for, patch rewrites the package's files, and packageExtensions adds fields to the package's package.json](../images/fix-tools.svg)

| What to fix | Means | Example |
|---|---|---|
| The version that a dependency asks for | `overrides` | Make the vulnerable `minimist` 0.2.4 or later, whatever the dependency asks for |
| The files of a dependency's package | `pnpm patch` | Add a line to the `index.js` of `ms` |
| The dependency declarations in a dependency's `package.json` | `packageExtensions` | Add the forgotten `picocolors` to the dependencies of `legacy-fmt` |

All three become unnecessary once the dependency itself is fixed. After you move up to the fixed version, remove the setting you wrote.

If these are not enough, there is also a way to step in with JavaScript in `.pnpmfile.mjs`. If you write a function named `readPackage`, you can freely rewrite the `package.json` of each package fetched from the registry before resolution.

# Inspecting dependencies

Even if `package.json` lists only three dependencies, `node_modules` holds many times that many packages. You may want to know why each package is installed, whether any of them are out of date, and whether any have reported vulnerabilities. pnpm commands answer these questions, so you do not have to walk around inside `node_modules`.

| What you want to know | Command |
|---|---|
| What is installed | `pnpm list` |
| Why it is installed (who depends on it) | `pnpm why <pkg>` |
| Whether newer versions are out | `pnpm outdated` |
| Whether vulnerabilities have been reported | `pnpm audit` |
| What the licenses are | `pnpm licenses list` |

`pnpm list` and `pnpm why` walk the dependency tree in opposite directions. `list` goes down from the dependent to the dependency, and `why` goes up from the dependency to the dependent.

![pnpm list goes down from the project to its dependencies, and pnpm why goes up from a dependency to the project](../images/list-why.svg)

`pnpm outdated` and `pnpm audit` exit with code 1 when they find something. If you put them in a CI job as they are, the job fails when there are outdated or vulnerable dependencies.

The example project in this chapter has `chalk` 4.1.0 and `debug` in `dependencies` and `prettier` in `devDependencies`.

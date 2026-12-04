# Reading `pnpm-lock.yaml`

The lockfile is written by pnpm and is not meant to be edited by hand. Still, it helps to know its structure when you review a lockfile diff or feed the file to a vulnerability scanner.

## Two YAML documents

A pnpm 12 lockfile can consist of two YAML documents separated by `---`. The lockfile of the example project also starts with `---` on its first line.

```console
$ head -n 12 pnpm-lock.yaml
---
lockfileVersion: '9.0'

importers:

  .:
    configDependencies: {}
    packageManagerDependencies:
      pnpm:
        specifier: 12.23.0
        version: 12.23.0
```

![pnpm-lock.yaml is split into a first document that records the version of pnpm itself and a second document that records the project's dependencies](../images/lockfile-docs.svg)

The first document records the version of pnpm itself (`packageManagerDependencies`) and the config dependencies (`configDependencies`). When you pin the pnpm version in `package.json`, the hashes of that version's executables for every OS and CPU are listed here. The second document is the main body, which records the project's dependencies.

**If you write a tool that reads lockfiles, assume that there are two documents.** If you read only the first document with a YAML library, you get just the first document, and the project looks as if it had no dependencies. To get the project's dependencies, read the last document.

## The second document

The second document has three sections: `importers`, `packages`, and `snapshots`. The following is the second document of the example project, with only the `chalk` entries kept in `packages` and `snapshots`.

```yaml
lockfileVersion: '9.0'

settings:
  autoInstallPeers: true
  excludeLinksFromLockfile: false

importers:

  .:
    dependencies:
      chalk:
        specifier: ^4.1.0
        version: 4.1.0
      debug:
        specifier: ^4.4.3
        version: 4.4.3(supports-color@7.2.0)
    devDependencies:
      prettier:
        specifier: ^3.10.1
        version: 3.10.1

packages:

  chalk@4.1.0:
    resolution: {integrity: sha512-qwx12AxXe2Q5xQ43Ac//I6v5aXTipYrSESdOgzrN+9XjgEpyjpKuvSGaN4qE93f7TQTlerQQ8S+EQ0EyDoVL1A==}
    engines: {node: '>=10'}

snapshots:

  chalk@4.1.0:
    dependencies:
      ansi-styles: 4.3.0
      supports-color: 7.2.0
```

| Section | What it records |
|---|---|
| `importers` | The direct dependencies of each project. `specifier` is the range written in `package.json`, and `version` is the chosen version |
| `packages` | The source and content hash (`resolution`) of each package, and metadata such as `engines` |
| `snapshots` | How the dependencies of each package were resolved |

The `.` under `importers` stands for the root of the project; in a workspace, the path of each project is listed here. The version of `debug` has parentheses, `4.4.3(supports-color@7.2.0)`, because `debug` asks for `supports-color` as an optional peer dependency and the `supports-color` 7.2.0 that `chalk` brought in was used for it. The same package is recorded as a separate entry if its peer dependencies resolve differently.

## Committing and merging

Commit the lockfile together with `package.json`. If merging branches causes a lockfile conflict, do not fix it by hand; run `pnpm install`. If each side of the conflict is a valid lockfile, pnpm merges the two.

```console
$ git merge add-pify
Auto-merging package.json
Auto-merging pnpm-lock.yaml
CONFLICT (content): Merge conflict in pnpm-lock.yaml
Automatic merge failed; fix conflicts and then commit the result.
$ pnpm install
Merge conflict detected in pnpm-lock.yaml and successfully merged
? Verifying lockfile against supply-chain policies (0/11 entries)...
✓ Lockfile passes supply-chain policies (11/11 entries in 68ms)
Packages: +1
+
Progress: resolved 1, reused 4, downloaded 0, added 1, done

dependencies:
+ picocolors 1.1.1

Done in 79ms using pnpm v12.23.0
```

In this example, one branch added `picocolors` and the other added `pify`. After `pnpm install`, the lockfile contains both, so run `git add pnpm-lock.yaml` and create the merge commit.

To bring only the lockfile in line with `package.json`, without touching `node_modules`, use `pnpm install --lockfile-only`.

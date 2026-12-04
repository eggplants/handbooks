# Adding, updating, and removing dependencies

If `package.json` says `"chalk": "^4.1.0"`, which version of `chalk` does the project actually use? You cannot tell from `package.json` alone. `^4.1.0` is the range "4.1.0 or later but below 5.0.0", and it is `pnpm-lock.yaml` that records which version in that range is used.

![The range in package.json, the single version recorded in the lockfile, and the versions on the registry. install keeps the lockfile as it is, update moves to the newest version within the range, and update --latest moves to the newest version outside the range](../images/range-lock.svg)

Commands that deal with dependencies differ in which of these two files they change, and how.

| Command | Range in `package.json` | Version in the lockfile |
|---|---|---|
| `pnpm install` | Unchanged | Unchanged if it satisfies the range |
| `pnpm add <pkg>` | Writes a new one | Records the newest version within the range |
| `pnpm update` | Raises the lower bound to the newer version | Raises to the newest version within the range |
| `pnpm update --latest` | Rewrites the range | Raises to the version of the `latest` tag |
| `pnpm remove <pkg>` | Removes it | Removes it |

Suppose a project uses `chalk` 4.1.0 and the registry has 4.1.2 and 6.0.1. No matter how often you run `pnpm install`, it stays at 4.1.0. `pnpm update` raises it to 4.1.2 within the range, and `pnpm update --latest` goes beyond the range to 6.0.1. A newer version comes in only when you explicitly update.

The kinds of dependencies are the same as in npm, and they are separated by field in `package.json`.

| Field | When to use it | Option of `pnpm add` |
|---|---|---|
| `dependencies` | Needed at run time | none, `-P` |
| `devDependencies` | Needed only for development and testing | `-D` |
| `optionalDependencies` | Packages whose installation may fail without failing the whole install | `-O` |
| `peerDependencies` | Packages that the consuming project is expected to provide (plugins, for example) | `--save-peer` |

A package added with `--save-peer` is written to `peerDependencies` and also to `devDependencies`, so that you can run it locally.

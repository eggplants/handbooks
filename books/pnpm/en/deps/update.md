# `pnpm update`: update dependencies

The `chalk` installed earlier is still at 4.1.0. `package.json` says `"chalk": "^4.1.0"`, and the registry now has 4.1.2 and 6.0.1. Which command you use depends on how far you want to go.

First, see which dependencies have newer versions with `pnpm outdated` ([`pnpm outdated`: find dependencies with newer versions](../inspect/outdated.md)).

```console
$ pnpm outdated
┌─────────┬─────────┬────────┐
│ Package │ Current │ Latest │
├─────────┼─────────┼────────┤
│ chalk   │ 4.1.0   │ 6.0.1  │
└─────────┴─────────┴────────┘
```

## Updating within the range

`pnpm update` without arguments raises every dependency to the newest version within its range in `package.json`. For the range `^4.1.0`, that is 4.1.2.

```console
$ pnpm update
✓ Lockfile passes supply-chain policies (verified 391ms ago)
Packages: +1 -1
+-
Progress: resolved 1, reused 8, downloaded 1, added 1, done

dependencies:
- chalk 4.1.0
+ chalk 4.1.2 (6.0.1 is available)

Done in 76ms using pnpm v12.23.0
$ git diff -U0 package.json
diff --git a/package.json b/package.json
index 1269602..dca2811 100644
--- a/package.json
+++ b/package.json
@@ -24 +24 @@
-    "chalk": "^4.1.0",
+    "chalk": "^4.1.2",
```

Both the lockfile and the lower bound of the range in `package.json` move up to 4.1.2. The kind of prefix, `^` or `~`, is preserved. If you do not want `package.json` to change, add `--no-save`. Then only the lockfile changes.

```console
$ pnpm update --no-save
✓ Lockfile passes supply-chain policies (verified 933ms ago)
Packages: +1 -1
+-
Progress: resolved 1, reused 9, downloaded 0, added 1, done

dependencies:
- chalk 4.1.0
+ chalk 4.1.2 (6.0.1 is available)

Done in 20ms using pnpm v12.23.0
$ git diff --stat
 pnpm-lock.yaml | 8 ++++----
 1 file changed, 4 insertions(+), 4 deletions(-)
```

## `--latest`: update beyond the range

With `--latest` (`-L`), pnpm ignores the range, raises the dependency to the version of the `latest` tag, and rewrites the range in `package.json` to match. Because this crosses major versions, it is safer to name the dependency you are updating and check them one at a time.

```console
$ pnpm update --latest chalk
✓ Lockfile passes supply-chain policies (verified 567ms ago)
Packages: +2 -7
++-------
Progress: resolved 2, reused 1, downloaded 1, added 2, done

dependencies:
- chalk 4.1.0
+ chalk 6.0.1

Done in 157ms using pnpm v12.23.0
$ git diff -U0 package.json
diff --git a/package.json b/package.json
index 1269602..c8b71b8 100644
--- a/package.json
+++ b/package.json
@@ -24 +24 @@
-    "chalk": "^4.1.0",
+    "chalk": "^6.0.1",
```

`chalk` 6 has no dependencies, so the packages that 4.1.0 had brought in were all removed, which gives `Packages: +2 -7`.

## Updating to a specific major version

Pass `<name>@<range>` to update to the newest version in that range. `chalk@5` means the newest 5.x.

```console
$ pnpm update chalk@5
✓ Lockfile passes supply-chain policies (verified 723ms ago)
Packages: +1 -4
+----
Progress: resolved 1, reused 3, downloaded 1, added 1, done

dependencies:
- chalk 4.1.0
+ chalk 5.6.2 (6.0.1 is available)

Done in 149ms using pnpm v12.23.0
$ git diff -U0 package.json
diff --git a/package.json b/package.json
index 1269602..5bb2500 100644
--- a/package.json
+++ b/package.json
@@ -24 +24 @@
-    "chalk": "^4.1.0",
+    "chalk": "5",
```

**What gets written to `package.json` this time is the range you passed (`"5"`).** Unlike with `--latest`, pnpm does not write `^5.6.2`. `"5"` is a range that any 5.x satisfies, so if that is not what you intended, fix `package.json` and then run `pnpm install`.

## Choosing which dependencies to update

Names can be patterns, and a leading `!` excludes. Put them in quotes so that the shell does not interpret them.

```console
$ pnpm update "@babel/*"
$ pnpm update "@babel/*" "!@babel/core"
```

With `-i` (`--interactive`), the dependencies that have newer versions are listed and you can pick which ones to update in the terminal. Combined with `--latest`, you can pick, one by one, the dependencies whose major version to raise.

| Option | Description |
|---|---|
| `--latest`, `-L` | Ignores the range and raises to the version of the `latest` tag |
| `--interactive`, `-i` | Picks the dependencies to update in the terminal |
| `--no-save` | Updates only the lockfile without changing `package.json` |
| `--prod`, `-P` | Updates only `dependencies` and `optionalDependencies` |
| `--dev`, `-D` | Updates only `devDependencies` |
| `--tag <tag>` | Raises to the version of the specified tag |
| `--depth <number>` | How deep in the dependency tree to update. The default is unlimited, and `0` means direct dependencies only |

## Freshly published versions are skipped

Neither `pnpm update` nor `--latest` considers a version that was published less than `minimumReleaseAge` (1 day by default) ago. A version that has only just received the `latest` tag is not chosen until that time has passed ([`minimumReleaseAge`: avoid freshly published versions](../security/release-age.md)).

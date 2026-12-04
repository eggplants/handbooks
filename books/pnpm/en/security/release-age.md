# `minimumReleaseAge`: avoid freshly published versions

The bad version of a hijacked package is, in most cases, discovered and removed within a few hours of being published. So if you wait a while before using a newly published version, you stay clear of those hours. `minimumReleaseAge` decides how many minutes must have passed since publication before a version becomes a candidate for installation. The default is 1440 minutes (1 day).

![Versions that are too new are dropped from the candidates, and the newest version within the range that meets the minimum age is chosen](../images/release-age.svg)

In the environment used for the examples in this book, the global settings change it to 10080 minutes (7 days).

```console
$ pnpm config get minimumReleaseAge
10080
```

## When you specify a range

The newest `@types/node` is 26.6.11, which came out 6 days ago. If you add it by name only, pnpm skips 26.6.11, which does not meet the 7-day minimum, and chooses the one before it, 26.6.10.

```console
$ pnpm add -D @types/node
✓ Lockfile passes supply-chain policies (verified 7m ago)
Packages: +2
++
Progress: resolved 2, reused 5, downloaded 0, added 2, done

devDependencies:
+ @types/node 26.6.10

Done in 27ms using pnpm v12.23.0
```

`pnpm update` and `pnpm outdated` likewise do not consider versions that do not meet the minimum age.

## When you specify exactly one version

If you name a version that does not meet the minimum age, there is nothing else to choose, so it is an error.

```console
$ pnpm add -D @types/node@26.6.11
✓ Lockfile passes supply-chain policies (verified 7m ago)
Error: ERR_PNPM_NO_MATURE_MATCHING_VERSION

  × adding a new package
  ╰─▶ 1 version does not meet the minimumReleaseAge constraint:
        @types/node@26.6.11 was published at 2026-11-26T00:49:59.710Z, within the minimumReleaseAge cutoff (2026-11-25T15:45:37.685Z)
  help: Run the install interactively to approve these picks, add them to minimumReleaseAgeExclude in pnpm-workspace.yaml, or wait for the packages to mature (move referenceTime forward if it is set).
```

As the `help:` line says, if you run the command in a terminal, pnpm asks on the spot whether to allow it.

## A too-new version in the lockfile

With `--minimum-release-age 0`, you can lift the limit for that one command and install the version. However, the versions recorded in the lockfile are checked again on the next `pnpm install`.

```console
$ pnpm add -D @types/node@26.6.11 --minimum-release-age 0
✓ Lockfile passes supply-chain policies (verified 7m ago)
Packages: +2
++
Progress: resolved 2, reused 4, downloaded 1, added 2, done

devDependencies:
+ @types/node 26.6.11

Done in 112ms using pnpm v12.23.0
$ rm -rf node_modules && pnpm install
? Verifying lockfile against supply-chain policies (0/11 entries)...
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             node_modules/.pnpm
✗ Lockfile failed supply-chain policy check (11/11 entries in 78ms)
Lockfile is up to date, resolution step is skipped
Error: ERR_PNPM_MINIMUM_RELEASE_AGE_VIOLATION

  × installing dependencies
  ╰─▶ 1 lockfile entries failed verification:
        @types/node@26.6.11 was published at 2026-11-26T00:49:59.710Z, within the minimumReleaseAge cutoff (2026-11-25T15:45:44.051Z)
  help: The lockfile contains entries that the active policies reject. This can mean the lockfile is stale, or that someone committed a lockfile that bypassed the policy locally — inspect recent changes to pnpm-lock.yaml before trusting it. If the changes look expected, run "pnpm clean --lockfile" and then "pnpm install" to rebuild from a fresh resolution. If the fresh resolution still fails and you trust the affected packages, relax the policy that flagged them.
```

**If you commit a lockfile that contains a version installed with `--minimum-release-age 0`, it stops other people's `pnpm install`.** Other people and CI check it again with the same settings. The same happens when someone with looser settings commits a lockfile. This error is a prompt to check that no unexpected change has slipped into the lockfile.

## Excluding specific packages

A version that you want to install right away even though it was just published, such as a fix for a vulnerability, can be excluded by listing it in `minimumReleaseAgeExclude`. A name alone excludes all versions of that package, and a name with `@` and a version excludes only that version.

```console
$ cat pnpm-workspace.yaml
minimumReleaseAgeExclude:
  - "@types/node@26.6.11"
$ pnpm install
? Verifying lockfile against supply-chain policies (0/11 entries)...
✓ Lockfile passes supply-chain policies (11/11 entries in 66ms)
Lockfile is up to date, resolution step is skipped
Packages: +11
+++++++++++
Progress: resolved 11, reused 11, downloaded 0, added 11, done

dependencies:
+ chalk 4.1.0
+ debug 4.4.3

devDependencies:
+ @types/node 26.6.11
+ prettier 3.10.1

Done in 79ms using pnpm v12.23.0
```

If the fixed version does not meet the minimum age, `pnpm audit --fix` adds it to this list automatically.

## Changing the minimum age

You can write the value in the project's `pnpm-workspace.yaml` or in the machine's global settings. If you write it in the project, it applies to everyone who works on that project and to CI.

```yaml
# pnpm-workspace.yaml
minimumReleaseAge: 10080
```

Setting it to `0` removes the limit. To change it for a single command only, add `--minimum-release-age <minutes>` to `pnpm install`, `pnpm add`, `pnpm update`, or `pnx`.

**Only `pnpm self-update` ignores the value in the project's `pnpm-workspace.yaml`.** Updating pnpm itself follows the default of 1 day, the global settings, an environment variable, or a value given on the command line. This prevents a repository's settings from loosening the restriction on updating pnpm or, conversely, from keeping you on an old pnpm.

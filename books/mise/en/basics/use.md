# `mise use`: install a tool and write it to the config

When you start a new project, the first thing you decide is the language version. In mise, `mise use` does two things at once: it installs the version you chose and records it in the config file.

## Using a tool once without writing it to the config

Before you write any config, see how mise installs a tool and runs it. `mise exec` puts the specified version of a tool on `PATH` and runs the command after `--`.

```console
$ mise exec node@24 -- node --version
mise by @jdx – installing 1 tool
mise node@24.22.3 v24.22.3
mise node@24.22.3 11.19.1
mise ✓ node@24.22.3  1.8s  node-v24.22.3-linux-x64.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 1.8s
v24.22.3
```

Node.js 24 was not installed, so mise installed it first and then ran `node --version`. The last line is the output of the command. This operation creates no config file and does not change the current shell's environment.

## Adding a tool to a project

Create a project directory and run `mise use` in it.

```console
$ mkdir -p ~/src/hello && cd ~/src/hello
$ mise use node@24
mise by @jdx – installing 1 tool
mise ⇢ node@24.22.3  3ms · already installed
mise ████████████████ 1/1 · installed 0 tools · 1 already installed in 3ms
mise ~/src/hello/mise.toml tools: node@24.22.3
```

Because 24.22.3, which you installed a moment ago, is already there, the installation is skipped. The last line tells you what was written to `mise.toml`.

```console
$ cat mise.toml
[tools]
node = "24"
```

What was written is `24`, not `24.22.3`. This is a request for "any version that starts with 24", and mise decides which version to actually use at that moment. How to write version requests, and how to lock in the same version, are explained in [Specifying versions](../tools/versions.md) and [`mise.lock`: lock the resolved versions](../tools/lock.md).

Now that the config is written, you no longer need to pass a version to `mise exec`.

```console
$ mise exec -- node --version
v24.22.3
```

**`mise use` does not change the `PATH` of the shell you ran it in.** If you type just `node --version` at this point, `node` is not found. Until you integrate mise with your shell, put `mise exec --` in front of the command. You will do the integration on the last page of this chapter, [`mise activate`: integrate with your shell](activate.md).

## Checking which tools are active

`mise ls --current` lists the tools that are active in the current directory.

```console
$ mise ls --current
node  24.22.3  ~/src/hello/mise.toml  24
```

From the left, the columns are the tool name, the version actually used, the file that contains the request, and the request as written. When a different version from the one you expected is in use, the third column tells you which file is taking effect.

## Adding a tool by name only

Besides language runtimes, you can add command-line tools the same way. If you give no version, the request `latest` is written.

```console
$ mise use ripgrep
mise by @jdx – installing 1 tool
mise ✓ ripgrep@16.0.0  600ms  ripgrep-16.0.0-x86_64-unknown-linux-gnu.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 601ms
mise ~/src/hello/mise.toml tools: ripgrep@16.0.0
$ cat mise.toml
[tools]
node = "24"
ripgrep = "latest"
$ mise exec -- rg --version | head -1
ripgrep 16.0.0 (rev 669cb4c755)
```

The tool's name is `ripgrep`, and the command's name is `rg`. mise puts the executables that a tool provides on `PATH` as they are. You can find out which names you can install with `mise search <term>` or `mise registry`.

## Where tools are stored

Installed tools are stored not in the project but in `~/.local/share/mise/installs/<tool>/<version>`. However many projects use the same version, there is only one copy. The only thing placed in the project is `mise.toml`, so if you commit it to Git, anyone who clones the project can get the same tools with `mise install`.

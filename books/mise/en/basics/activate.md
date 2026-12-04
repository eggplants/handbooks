# `mise activate`: integrate with your shell

So far, you have put `mise exec --` in front of every command you ran. In a shell where you work interactively, that is tedious. You want `node` to run the project's Node.js when you type it, and to go back to normal when you leave the directory. Shell integration (activation) does this switching.

## Adding one line to your shell config

For bash, add the following line to `~/.bashrc`.

```console
$ echo 'eval "$(mise activate bash)"' >> ~/.bashrc
```

For zsh and fish, do this.

```sh
# zsh: write this in ~/.zshrc
eval "$(mise activate zsh)"
```

```sh
# fish: write this in ~/.config/fish/config.fish
mise activate fish | source
```

If `mise` is not on your `PATH`, write `~/.local/bin/mise` in place of `mise`. After integration, mise adds its own location to `PATH`. After you add the line, open a new shell.

## Switching as you change directories

In the new shell, enter the project.

```console
$ cd ~/src/hello
$ node --version
v24.22.3
$ echo $NODE_ENV
development
$ which node
/home/alice/.local/share/mise/installs/node/24/bin/node
```

Without `mise exec`, the Node.js from `[tools]` runs and the variable from `[env]` is set. The result of `which` shows that the tool's directory has been added to `PATH`.

When you leave the project, both go back to how they were.

```console
$ cd ..
$ node --version
mise ERROR No version is set for shim: node. Run `mise use -g node@24.22.3` to set a default, or `mise x node@24.22.3 -- node` to run it once.
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
$ echo "NODE_ENV=[$NODE_ENV]"
NODE_ENV=[]
```

`NODE_ENV` is now empty. `node` produces a mise error rather than `command not found`. This means that a `node` installed by mise exists, but no version has been chosen for this directory.

## Choosing the version to use outside a project

As the error suggests, adding `-g` (`--global`) to `mise use` lets you choose the version to use outside a project.

```console
$ mise use -g node@lts
mise by @jdx – installing 1 tool
mise node@26.13.1 v26.13.1
mise node@26.13.1 11.20.0
mise ✓ node@26.13.1  1.9s  node-v26.13.1-linux-x64.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 1.9s
mise ~/.config/mise/config.toml tools: node@26.13.1
$ cat ~/.config/mise/config.toml
[tools]
node = "lts"
```

It was written to `~/.config/mise/config.toml` in your home directory. This is the global config, and mise reads it in every directory. If the project's `mise.toml` specifies the same tool, the project's setting is used.

```console
$ node --version
v26.13.1
$ cd ~/src/hello
$ node --version
v24.22.3
```

Outside the project, the LTS release, 26, runs. Inside `~/src/hello`, 24 runs.

## Verifying the integration

```console
$ mise doctor | head -4
version: 2026.11.14 linux-x64 (2026-11-24)
activated: yes
shims_on_path: yes
self_update_available: yes
```

If it says `activated: yes`, the integration is working. If it stays `no`, check that the line you added is in a config file that this shell reads.

Besides integrating with the shell, there is another mechanism called shims. You need it when you use mise's tools from programs that do not read your shell config, such as editors and IDEs. How shims work and when to use which are explained in the [Shell integration](../shell/README.md) chapter in Part 2.

# Running scripts and commands

When you type `pnpm prettier`, what does pnpm run it as? The name in `pnpm <name>` could be a pnpm command, a script in `package.json`, or a command that a dependency installed. pnpm checks them in the following order and runs the first match.

![A name passed to pnpm is looked up as a pnpm command, then as a script in package.json, then as a command in node_modules/.bin](../images/run-lookup.svg)

1. A pnpm command (such as `install`, `add`, and `update`). For `clean`, `setup`, `deploy`, `rebuild`, and `tasks`, however, a script with the same name takes precedence.
2. A script in `scripts` in `package.json`. This is the same as `pnpm run <name>`.
3. A command in `node_modules/.bin`, or a command on your PATH. This is the same as `pnpm exec <name>`.

To be explicit about which one you mean, write `pnpm run` or `pnpm exec`. If a script and a pnpm command have the same name and you want the pnpm command, write `pnpm pm <name>`.

However you run it, `node_modules/.bin` is added to the front of PATH. A command installed in the project works by name alone, without a global installation. To run a command that is not installed in the project just once, use `pnx`.

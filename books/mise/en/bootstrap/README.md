# bootstrap

What do you do to get a new machine into a usable state? You install a few commands with the package manager, clone your dotfiles repository, add a few lines to your shell config, and install language runtimes. You know the steps more or less by heart, but each time you forget something, and weeks later you notice that "that command isn't installed".

`mise bootstrap` turns these steps into a declaration. You write how you want the machine to be in `[bootstrap]` in the global config, and when you run `mise bootstrap`, mise compares the current machine with the declaration and fills in only what is missing.

## What you can declare

| Section | What it declares |
|---|---|
| `[bootstrap.packages]` | OS packages installed with apt, dnf, pacman, Homebrew, WinGet, and others |
| `[bootstrap.repos]` | Git repositories to keep cloned |
| `[dotfiles]` | Tracking, deploying, and partial edits (the previous chapter) |
| `[bootstrap.mise_shell_activate]` | Writing `mise activate` into shell config files |
| `[bootstrap.user]` | The login shell |
| `[bootstrap.services]` | User services |
| `[tools]` | Tools that mise installs |
| `[bootstrap.hooks]` | Commands to run at set points |
| `[tasks.bootstrap]` | The remaining steps that none of the above covers |

You can also declare users and groups, system files, firewalls, Docker Compose projects, macOS settings (such as the Dock and Finder), and systemd units and LaunchAgents.

It is worth keeping the difference between `[tools]` and `[bootstrap.packages]` in mind. Tools in `[tools]` are installed by mise into its own storage, and their versions switch per project. Packages in `[bootstrap.packages]` are installed into the system by the OS package manager, and there is one per machine. Write the things whose version you want to set per project in `[tools]`, and libraries and commands that you need only one of per machine in `[bootstrap.packages]`.

## The order of execution

`mise bootstrap` applies the declarations in a fixed order. The main ones are as follows.

![mise bootstrap applies packages, repositories, dotfiles, shell, tools, and tasks, in that order](../images/bootstrap-order.svg)

1. Packages (`packages`)
2. Repositories (`repos`)
3. dotfiles (`dotfiles`)
4. Shell config (`mise-shell-activate`)
5. Tools (`tools`)
6. The `bootstrap` task (`task`)

The order has a reason. Packages come first, so you can install Git as a package and then clone repositories. Repositories come before dotfiles, so you can use the cloned dotfiles repository as the source and deploy from it. Tools come before the task, so the `bootstrap` task can use a tool you have just installed.

The name in parentheses is the name of each part, and you use it with `--only` and `--skip` to choose which parts to run.

## It does not run automatically

**mise never applies `[bootstrap]` on its own.** Neither `mise install` nor an activated shell touches `[bootstrap]`. It runs only when you run `mise bootstrap`, or a command for one part such as `mise bootstrap packages apply`, yourself. Installing packages often involves `sudo`, so it is not set up to run just because you ran `cd`.

For the parts that have declarations, mise compares them with the current state and changes only what differs. You can therefore run it as many times as you like, every time you change the config.

This chapter continues with the `laptop` from the previous chapter. The global config contains two tracking declarations.

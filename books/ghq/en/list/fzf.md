# Picking a repository with `fzf` and moving into it

Once you have more than a few dozen repositories, choosing from a list is faster than typing a name to look for one. Pass the output of `ghq list -p` to a filtering tool such as fzf or peco, and pass the line you choose to `cd`.

```console
$ cd "$(ghq list -p | fzf)"
```

If you use peco, replace `fzf` with `peco`.

## Making it a shell function

It is too long to type every time, so make it a shell function. The following function works in both bash and zsh.

```sh
# Put this in ~/.bashrc or ~/.zshrc
repo() {
  local dir
  dir=$(ghq list -p | fzf) && cd "$dir"
}
```

If you quit fzf without choosing anything, fzf returns a non-zero exit status, so `cd` is not run.

With fzf's `--preview`, you can show the README of the repository you are choosing next to the list.

```sh
repo() {
  local dir
  dir=$(ghq list -p | fzf --preview 'cat {}/README.md 2>/dev/null') && cd "$dir"
}
```

## Binding it to a key in `zsh`

In zsh, you can also make it callable with a single key press. The following example binds it to Ctrl+].

```zsh
# ~/.zshrc
ghq-cd-widget() {
  local dir
  dir=$(ghq list -p | fzf) || { zle reset-prompt; return; }
  BUFFER="cd -- ${(q)dir}"
  zle accept-line
}
zle -N ghq-cd-widget
bindkey '^]' ghq-cd-widget
```

Because the `cd` to the chosen repository is written on the command line before it runs, a record of the move also stays in the shell history.

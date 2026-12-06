# Recipes

`rg` concentrates on searching. It does not take on rewriting files, aggregating results, or operating an editor. Instead, its output forms (`-l`, `-0`, `--json`, `--vimgrep`) are arranged so that they combine easily with other commands.

This chapter collects worked examples of passing the output of `rg` to `sed`, `jq`, and an editor, the differences when moving from `grep` or `git grep`, and how to investigate when there are no results. Every recipe is written in the same order: the problem, the command, an explanation of each part, and variations and cautions.

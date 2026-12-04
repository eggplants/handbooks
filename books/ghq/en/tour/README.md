# Quick tour

Most of what you do with ghq day to day comes down to three actions, repeated: fetch a repository, list the repositories you have, and move into one of them.

![Fetch with ghq get, list with ghq list, then move with cd](../images/get-list-cd.svg)

`ghq get` fetches and `ghq list` lists. Moving is the job of `cd`; ghq itself does not change your directory. Both commands print repository paths, so you only need to pass their output to `cd`.

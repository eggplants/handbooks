# Getting repositories from `gh` lists

The GitHub CLI (`gh`) can print a list of repositories obtained from the GitHub API, one per line. You can leave authentication and pagination to `gh`, so all you have to do is pass the output to `ghq get`.

## Repositories you have starred

Repositories that you starred so that you could read them later are easier to read if you keep them all on your machine.

```console
$ gh api --paginate user/starred --jq '.[].full_name' | ghq get -P --shallow
```

`user/starred` returns the repositories starred by the user logged in with `gh`. `--paginate` retrieves all the pages, and `--jq` extracts only `<owner>/<repo>`.

To get another user's stars, use `users/<username>/starred`.

```console
$ gh api --paginate users/alice/starred --jq '.[].full_name' | ghq get -P --shallow
```

If you have hundreds of stars, getting them takes both time and disk space. If you only want to read them, add `--shallow` or `--partial blobless` ([Limiting the branches and history you clone](../get/narrow.md)).

## Repositories of an organization

When you join your team's organization, you may want to have all of its repositories on your machine. List the organization's repositories with `gh repo list` and pass them to `ghq get`.

```console
$ gh repo list x-motemen --limit 1000 --json nameWithOwner --jq '.[].nameWithOwner' | ghq get -P
```

By default, `gh repo list` prints at most 30 repositories. Raise the limit with `--limit`.

To exclude archived repositories, add `--no-archived`; to exclude forks, add `--source`.

```console
$ gh repo list x-motemen --limit 5 --no-archived --source --json nameWithOwner --jq '.[].nameWithOwner'
x-motemen/ghq
x-motemen/git-pr-release
x-motemen/gore
x-motemen/blogsync
x-motemen/gobump
```

If you pass a username instead of an organization name, you can get that user's repositories. Private repositories are also included in the list if the user logged in with `gh` has permission to read them.

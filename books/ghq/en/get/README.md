# How `ghq get` turns an argument into a location

`ghq get` goes through several stages to turn the argument string into a location. Knowing the order makes it easier to see which stage an option or a setting affects.

![Whichever form you pass, ghq converts it to a single URL and then settles on a single location](../images/get-inputs.svg)

1. ghq converts the string to a URL. For a shorthand such as `x-motemen/ghq`, it fills in `https://github.com/`, and it rewrites an SCP-style `git@github.com:x-motemen/ghq.git` as `ssh://git@github.com/x-motemen/ghq.git`. If the string is only a repository name, ghq fills in the owner ([How the owner and host are filled in](owner.md)), and a relative path that starts with `./` or `../` is read as a position relative to the root ([Getting a sibling repository by relative path](relative.md)). With `-p`, ghq uses an SSH URL ([SSH and authentication](ssh.md)).
2. If the URL path contains `@`, ghq splits off what follows it as the branch name ([Limiting the branches and history you clone](narrow.md)).
3. ghq searches all the roots to see whether the repository is already cloned. If it finds the repository, it does nothing; with `-u`, it updates the repository ([`-u` / `--update`: update repositories you have already cloned](update.md)).
4. If ghq does not find the repository, it decides the location. The location is `<host>/<owner>/<repo>` under the per-URL root if one is configured for the URL, and under the primary root otherwise ([`ghq.<url>.root`: use separate roots for work and personal repositories](../root/url-root.md)).
5. ghq decides the VCS. For github.com it uses Git, and for any other host it detects the VCS by means such as settings and queries to the remote. If `--vcs` is given, ghq follows it ([VCS detection and `--vcs`](vcs.md)).
6. ghq clones with the command of that VCS.

Only the URL's host and path determine the `<host>/<owner>/<repo>` part under the root. Whether the URL is HTTPS or SSH, and which branch you ask for, make no difference. Because ghq also searches for local repositories by this relative path, you will not end up cloning the same repository twice by changing the protocol or the branch.

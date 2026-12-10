# Sync with a Git repository

You manage `compose.yaml` in a Git repository. Changes are merged after you check them in a pull request. Once merged, you want them to reach the project on the host. Arcane's Git sync takes the repository's `compose.yaml` into a project (Pull). In the other direction, it can also write a project's `compose.yaml` out to the repository (Push). There is also "Pull and push", which does both in one sync, so there are three directions in all.

The examples use Gitea as the internal Git server and sync `apps/site/compose.yaml` in the repository `alice/stack`.

![The two directions of Git sync. Pull takes the repository's compose.yaml into the project, and Push writes the project's compose.yaml out to the repository](../images/gitops-direction.svg)

## Register a repository

First, register the repository's location and authentication details. Add it under "Git Repositories" below Git Syncs in the sidebar, or register it in the CLI.

```console
$ arcane-cli repos create --name stack --url http://10.89.77.2:3000/alice/stack.git --auth-type http --username alice --token Gitea-pass-2026

  ✓ Repository created successfully
  ID                 0bfc9513-8a4f-4266-acaa-e33fc4215152
  Name               stack
  URL                http://10.89.77.2:3000/alice/stack.git
  Auth Type          http
  Enabled            true
$ arcane-cli repos test $(arcane-cli repos list --json | jq -r '.data[0].id')

  ✓ Repository connection test successful
$ arcane-cli repos branches $(arcane-cli repos list --json | jq -r '.data[0].id')

┌────────┬─────────┐
│ BRANCH │ DEFAULT │
├────────┼─────────┤
│ main   │ *       │
└────────┴─────────┘

Total: 1 branches
```

Choose the authentication type from `none`, `http` (user name and token), and `ssh` (key file). For SSH, choose how the server's host key is verified from `strict`, `accept_new`, and `skip` (SSH was not tested). A token written on the command line stays in the shell history. Enter a real token on screen instead. `--author-name` and `--author-email` of `repos create` become the author of the commits when Arcane pushes.

The "Provider" field in the registration sheet (GitHub, GitLab, Gitea, Bitbucket) is used for the form of links to files and commits. If you leave it empty, Arcane infers it from the URL. It is a different thing from the "Provider" in the project list.

## Pull: create a project from a repository

Create a sync. On screen, press "Add Sync" in Git Syncs.

![The sheet for adding a Git sync. Choose from three directions: Pull, Push, and Pull and push](../images/screen-gitops-add.png)

Choose "Pull" and set the sync's name, the repository, the branch, and the path of `compose.yaml` inside the repository. If you choose "Create a new project" in the "Project" field, a project named after the sync is created. If you choose an existing project, its files are overwritten with the repository's content. The values in the local `.env` remain (not tested). In the CLI's `--mode`, Pull is `deploy` and Push is `backup`.

```console
$ arcane-cli gitops create --name site --repo-id $(arcane-cli repos list --json | jq -r '.data[0].id') --branch main --compose-path apps/site/compose.yaml --project-name site --agent 0

  ✓ GitOps sync site created successfully (ID: 948a1d23-5bb9-4e6a-a36f-838193986956)
$ arcane-cli gitops list --agent 0

┌──────────────────────────────────────┬──────┬────────┬────────┬───────────┬─────────────┬─────────────────────┐
│ ID                                   │ NAME │ MODE   │ BRANCH │ AUTO-SYNC │ LAST STATUS │ LAST SYNC           │
├──────────────────────────────────────┼──────┼────────┼────────┼───────────┼─────────────┼─────────────────────┤
│ 948a1d23-5bb9-4e6a-a36f-838193986956 │ site │ deploy │ main   │ false     │ success     │ 2026-12-09 23:51:27 │
└──────────────────────────────────────┴──────┴────────┴────────┴───────────┴─────────────┴─────────────────────┘

  Showing: 1/1 gitops syncs
$ cat ~/arcane/projects/site/compose.yaml
services:
  site:
    image: nginx:alpine
    ports:
      - "8500:80"
```

Right after it was created, the first sync ran. The project `site` was created, and its `compose.yaml` has the repository's content. No container exists until you run `projects up`.

```console
$ arcane-cli projects up site --agent 0
 Network site_default Creating
 Network site_default Created
 Container site-site-1 Creating
 Container site-site-1 Created
 Container site-site-1 Starting
 Container site-site-1 Started
 Container site-site-1 Waiting
 Container site-site-1 Healthy

  ✓ Project site started successfully
$ docker ps --format '{{.Names}} {{.Ports}}' --filter name=site
site-site-1 0.0.0.0:8500->80/tcp, [::]:8500->80/tcp
```

## Apply changes from the repository

In the repository, change the port to `8501`, commit, and push.

```console
$ cd ~/stack-src
$ sed -i 's/8500:80/8501:80/' apps/site/compose.yaml
$ git commit -q -am "move site to 8501"
$ git push -q origin main
$ cd ~
$ arcane-cli gitops sync site --agent 0

  ✓ Sync triggered successfully: Successfully synced compose file from apps/site/compose.yaml to project site
$ grep 850 ~/arcane/projects/site/compose.yaml
      - "8501:80"
$ docker ps --format '{{.Names}} {{.Ports}}' --filter name=site
site-site-1 0.0.0.0:8501->80/tcp, [::]:8501->80/tcp
```

The sync rewrote `compose.yaml`, and the running container was also recreated with the new port. `gitops sync` runs a sync right now.

Next, stop the project with `down` beforehand, change the port to `8503`, and sync. While the project is stopped, the sync only rewrites the file. The container is neither started nor recreated.

```console
$ cd ~/stack-src
$ sed -i 's/8501:80/8503:80/' apps/site/compose.yaml
$ git commit -q -am "move site to 8503"
$ git push -q origin main
$ cd ~
$ arcane-cli gitops sync site --agent 0

  ✓ Sync triggered successfully: Successfully synced compose file from apps/site/compose.yaml to project site
$ grep 850 ~/arcane/projects/site/compose.yaml
      - "8503:80"
$ docker ps --format '{{.Names}} {{.Ports}}' --filter name=site
```

## Sync automatically at a fixed interval

With `--auto-sync` and `--interval` (in minutes), Arcane pulls periodically.

```console
$ arcane-cli gitops update site --auto-sync --interval 1 --agent 0

  ✓ GitOps sync site updated successfully
$ grep 850 ~/arcane/projects/site/compose.yaml
      - "8504:80"
$ docker ps --format '{{.Names}} {{.Ports}}' --filter name=site
site-site-1 0.0.0.0:8504->80/tcp, [::]:8504->80/tcp
$ arcane-cli gitops update site --auto-sync=false --agent 0

  ✓ GitOps sync site updated successfully
```

The project was started again with `up`, auto sync was enabled, and then the port was changed to `8504` in the repository and pushed. Without a manual sync, a container with the new port was running after about a minute. In the Git Syncs list, "Auto Sync" shows "Enabled", and the "Commit" field shows the ID of the synced commit. "Sync Status" shows success or failure, and for a Push sync it shows "Backed up". The next screenshot was taken with auto sync still enabled on `site`, so its point in time differs from the order of the examples.

![The Git Syncs list. The Pull sync site and the Push sync shop-backup are listed](../images/screen-gitops-list.png)

## Push: write a project out to a repository

Keep the `compose.yaml` that you edit in Arcane on the host in the repository as a backup. Set the direction to "Push", and choose the project to write out and the directory inside the repository to write it to.

```console
$ arcane-cli repos update $(arcane-cli repos list --json | jq -r '.data[0].id') --author-name "Arcane Bot" --author-email arcane@example.com

  ✓ Repository updated successfully
  ID                 0bfc9513-8a4f-4266-acaa-e33fc4215152
  Name               stack
  URL                http://10.89.77.2:3000/alice/stack.git
  Auth Type          http
  Enabled            true
$ arcane-cli gitops create --name shop-backup --repo-id $(arcane-cli repos list --json | jq -r '.data[0].id') --branch main --mode backup --project shop --backup-directory backups/shop --agent 0

  ✓ GitOps sync shop-backup created successfully (ID: 78c0d784-c3c5-4574-8fac-d95c948719b4)
$ arcane-cli gitops status shop-backup --agent 0

  GitOps Sync Status
  ID                 78c0d784-c3c5-4574-8fac-d95c948719b4
  Auto Sync          false
  Last Sync          2026-12-09 23:53:24
  Last Status        success
  Last Commit        97797cff2eef20d098ca2ecb48abb710e4cc6729
$ curl -s -u alice:Gitea-pass-2026 'localhost:3000/api/v1/repos/alice/stack/git/trees/main?recursive=1' | jq -r '.tree[].path'
apps
apps/site
apps/site/compose.yaml
backups
backups/shop
backups/shop/compose.yaml
$ curl -s -u alice:Gitea-pass-2026 'localhost:3000/api/v1/repos/alice/stack/commits?limit=1' | jq -r '.[0] | [.commit.author.name, .commit.message] | @tsv'
Arcane Bot	Back up shop from Arcane (arcane)\n\nadded compose.yaml
```

The `compose.yaml` of `shop` was written to `backups/shop/`. The author of the commit is "Arcane Bot", which was set on the repository. For a Push sync, the setting that writes out every time you save a file (`--backup-on-save`) is enabled by default (not tested). Add paths other than `compose.yaml` with `--backup-path`. Before writing out, you can see the changes with `gitops preview`.

```console
$ arcane-cli gitops preview shop-backup --agent 0

  GitOps Push Preview
  State              clean
  Remote Commit      97797cff2eef20d098ca2ecb48abb710e4cc6729

┌──────┬────────┬──────────┐
│ PATH │ CHANGE │ CONFLICT │
├──────┼────────┼──────────┤
└──────┴────────┴──────────┘
```

"Pull and push" was not tested.

## When you delete a sync

Deleting a sync leaves the project.

```console
$ arcane-cli gitops delete site --agent 0 --yes

  ✓ GitOps sync site deleted successfully
$ arcane-cli projects list --agent 0 | grep -c site
1
```

Whether the containers remain, and whether the project can be reconnected to another sync, were not tested.

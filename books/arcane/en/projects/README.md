# The project list and daily operations

As projects accumulate, you want to tell at a glance which ones are running and which are stopped. The Projects screen is the place for that check and the entry point for the operations you use most.

## Reading the list

![The Projects list. The top shows the totals for all, Running, Stopped, and Archived, with a search box and filters below](../images/screen-projects-list.png)

The top row shows counts across the projects of all hosts: total, running, stopped, and archived. The search box and the filters ("Agent", "Tags", "Labels", "Updates", and "Status"; "Tags" appears after you tag a project) narrow the table. The table's columns are "Agent", "Name", "Tags", "Working Directory", "Provider", "Status", "Updates", and "Created". A project whose "Provider" is `Local` has its `compose.yaml` in a directory on the host. A project synced from a Git repository has a provider other than `Local` ([Sync with a Git repository](../gitops/README.md)).

Press "Update Projects" at the upper right, and a confirmation dialog appears. According to the dialog, Arcane checks all images for updates and redeploys the projects that are waiting for an update, on the agent selected on the screen. This was not tested ([Detect image updates and apply them](../updates/README.md)).

## Tag projects

When there are many projects, group them with tags. Press `+` in the "Tags" column of the list, or use `arcane-cli projects tag` in the CLI ([Operate with the CLI](../cli/README.md) explains how to set up the CLI).

```console
$ arcane-cli projects tag shop --agent 0 --add demo

  ✓ Tags updated for project shop
  Tags               demo
$ arcane-cli projects tags --agent 0

┌──────┬───────┐
│ NAME │ COLOR │
├──────┼───────┤
│ demo │ gray  │
└──────┴───────┘
```

Tags are managed per host. A project that has a tag shows it in the "Tags" column of the list.

## Stop a project and hide it from the list

Archive a project that you no longer use but do not want to delete. The "Archive" item in the "Actions" menu of the detail screen is available only while the project is stopped.

```console
$ arcane-cli projects down shop --agent 0

  ✓ Project shop stopped successfully
$ arcane-cli projects archive shop --agent 0

  ✓ Project shop archived successfully
$ arcane-cli projects counts --agent 0

  Project Counts
  runningProjects    1
  stoppedProjects    1
  totalProjects      3
  archivedProjects   1
  updatesAvailable   0
$ ls ~/arcane/projects
notes
shop
wiki
```

An archived project disappears from the list and is counted under "Archived" in the top row. It is also included in the total. The files remain on disk. Turn on the "Show archived" switch in the list and the project is visible again.

In the CLI, you cannot specify an archived project by name. Look up the ID with `--archived true`, and pass the ID to `unarchive`.

```console
$ arcane-cli projects list --agent 0 --archived true

┌──────────────────────────────────────┬──────┬─────────┬──────────┬─────────┬──────────────────────┐
│ ID                                   │ NAME │ STATUS  │ SERVICES │ RUNNING │ CREATED              │
├──────────────────────────────────────┼──────┼─────────┼──────────┼─────────┼──────────────────────┤
│ ef146f9f-a60d-44cb-b47e-95c9b99b95b2 │ shop │ stopped │ 2        │ 0       │ 2026-12-09T23:23:20Z │
└──────────────────────────────────────┴──────┴─────────┴──────────┴─────────┴──────────────────────┘

  Showing: 1/1 projects
$ arcane-cli projects unarchive "$(arcane-cli projects list --agent 0 --archived true --json | jq -r '.data[0].id')" --agent 0

  ✓ Project shop unarchived successfully
```

## The project menu

The "Actions" menu on the detail screen has the following items.

![The project's "Actions" menu. It lists Pull, Pull and watch output, Archive, Copy or Move, Export, Pin to Dashboard, and Destroy](../images/screen-project-actions.png)

- "Pull": pulls the project's images. It does not recreate the containers
- "Pull and watch output": pulls the images while you watch the output on screen
- "Archive": explained above
- "Copy or Move": copies the project to another host or moves it ([Move a project to another host, or export it](transfer.md))
- "Export": writes the project out to a single file ([Move a project to another host, or export it](transfer.md))
- "Pin to Dashboard": places a card for this project on the dashboard
- "Destroy": deletes the containers and the project files ([Run your first project](../basics/first-project.md))

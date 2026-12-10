# A tour of the interface

After you log in, the dashboard opens first. It is a screen of numbers and lists, but there are not many places to look. You pick the target of your operation in the sidebar on the left, and see its list and details in the area on the right.

## Sidebar

The sidebar items are divided into four groups.

| Group | Item | The screen it opens |
|---|---|---|
| Overview | Dashboard | A summary of the hosts' status |
| | Updates | Whether images have updates ([Detect image updates and apply them](../updates/README.md)) |
| | Security | Vulnerability scan results ([Scan for vulnerabilities](../ops/vulnerability.md)) |
| | Event Log | A record of Docker events ([Find out what happened](../events/README.md)) |
| Deploy | Projects | The list of Compose projects. Templates and Variables are below it |
| | Git Syncs | Git repositories and project sync ([Sync with a Git repository](../gitops/README.md)) |
| Resources | Containers | The list of containers |
| | Images | The list of images. Builds and registries are below it |
| | Networks | The list of networks. Ports and topology are below it |
| | Volumes | The list of volumes |
| Administration | Agents | The list of managed hosts ([Manage other hosts](../agents/README.md)) |
| | Settings | Settings for each managed host |
| | System | Settings for the manager as a whole: users, roles, API keys, authentication, notifications, backups, and more |

At the bottom of the sidebar you see the manager's version (`v3.2.1`) and the name of the logged-in user. Click the user name to open the account screen.

**"Settings" and "System" have different targets.** "Settings" holds per-host settings. At the top of the screen, "Applying settings for" chooses whether the target is "All Agents" or a single host. "System" holds the settings of the manager itself. For example, users and permissions are in System, and the default policy for pulling images is in Settings.

## Dashboard

Four cards line up at the top of the dashboard.

- "Online agents": the number of managed hosts that are connected (`1/1` means 1 of 1)
- "Needs attention": the number of items that need your attention
- "Updates": the number of images for which a new version was found
- "Risk score": a number computed from the vulnerability scan results. It is `-` if nothing has been scanned

Below the cards, "Agents" lists the managed hosts. For each host you can see the number of containers and images, the number of updates, the reclaimable space, and the CPU, memory, and disk usage. A button at the upper right switches between card view and table view.

Below that, the following widgets appear. The pencil button at the upper right of the screen lets you choose which widgets to show.

- "Needs attention": events that probably call for action. It shows a container that stopped with a non-zero exit code (within the last hour) and a host whose disk usage reached 85% or more. At 95% or more, Arcane treats the event as critical (the two disk values were confirmed in the source)
- "Reclaimable space": the combined size of unused images and volumes. The "Prune" button beside it opens a dialog for choosing what to delete. With the default values, volumes are not deleted ([Remove unused items](../images/prune.md))
- "Recent activity": the history of recent operations. You can filter it by "All", "Deploys", and "Failures"
- "Upcoming jobs": the scheduled jobs that will run next
- "Top memory": the containers that use the most memory

## Display language and theme

The display language is first chosen to match the browser's language setting. If the browser is set to Japanese, the interface is shown in Japanese. To change it, open the account screen from the user name in the sidebar, choose the "Preferences" tab, and pick a "Language" under "Language & Region". The same tab also lets you choose the light or dark theme, the color scheme, and the accent color. These settings are saved only for the logged-in user.

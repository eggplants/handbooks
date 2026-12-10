# Find out what happened

In the morning, the page of `web` is different from yesterday's. You do not remember applying an update. Did an automatic update run overnight, or did someone press a button on screen? Arcane has three places to look at what happened: the Event Log, activities, and jobs.

## Event Log: the list of what happened

The Event Log in the sidebar lists the events Arcane has noticed, newest first. It lists container creation, start, stop, and removal, image pulls and tagging, project deployments, Git syncs, and automatic updates. It records not only operations done from Arcane's screen or CLI but also the results of commands typed directly into the host's Docker (confirmed in the source).

![The Event Log. Git syncs, project deployments, image pulls, and automatic updates are listed newest first](../images/screen-events.png)

The counts at the top are the total and the numbers for Info, Success, Warning, and Error. Besides the search box, you can filter by agent, Type, and Severity. For example, if you filter Type to "System · Auto update", only the automatic update events remain.

The Event Log keeps events for only a short time. According to the source, a job named `event-cleanup` that runs every six hours deletes events older than 36 hours. You cannot change this period in the settings. To look into an image pull or an update from a week ago, see the activities below.

## Activities: the progress of long operations

Long operations such as pulling an image, checking for updates, and automatic updates are recorded as activities. Press the waveform button at the bottom of the sidebar to open the Activity Center, which lists recent operations and their status.

![The Activity Center. Image pulls, automatic updates, and image update checks are listed](../images/screen-activity-center.png)

In the CLI, look them up with `arcane-cli activities`.

```console
$ arcane-cli containers update web --agent 0

  ✓ Container web updated successfully
$ arcane-cli activities list --agent 0 -n 3 --json | jq -r '.data[] | [.type, .status, .resourceType + "/" + .resourceName, .startedBy.username] | @tsv'
auto_update	success	container/web	arcane
image_update_check	success	image/localhost:5000/acme/web:1	System
image_pull	success	image/localhost:5000/acme/web:1	arcane
```

The last column shows who started the operation. An update done from the screen or the CLI shows the logged-in user's name (`arcane`). Operations run by a schedule or by a webhook show `System` (confirmed in the source). The detail's "Started By" shows the display name, `Arcane Admin`, not `arcane`. An update check (`image_update_check`) shows `System` even when you run it by hand. The morning's question is answered by this column in the `auto_update` row.

See the details of one activity with `activities get`. The messages produced during the run are listed in order.

```console
$ arcane-cli activities get $(arcane-cli activities list --agent 0 -n 1 --json | jq -r '.data[0].id') --agent 0

  Activity Details
  ID                 55f6e71b-77f3-4839-89b3-4033767caa6b
  Type               auto_update
  Status             success
  Resource           container/web
  Progress           100%
  Step               Planning updates
  Started By         Arcane Admin
  Started            2026-12-10T00:05:53Z
  Ended              2026-12-10T00:05:54Z
  Duration           412ms

  Messages
2026-12-10T00:05:53Z [info] 1: Pulling from acme/web
2026-12-10T00:05:53Z [info] Digest: sha256:e09eeaef3785e68112d01d46fd42056613bccb74007df8f510f2899fc899f60c
2026-12-10T00:05:53Z [info] Status: Downloaded newer image for localhost:5000/acme/web:1
2026-12-10T00:05:54Z [info] Found 1 pending image update records
2026-12-10T00:05:54Z [success] Container updated
```

An update pressed by hand also shows the type `auto_update` ("Auto Update" on screen). You tell how the update was started from the "Started By" field.

`--type` filters by type, and `--status` filters by status (queued, running, success, failed, cancelled). To see only failed operations, use `--status failed`. Cancel a running activity with `activities cancel`.

Finished activities are deleted, oldest first, once they are older than 30 days or when there are more than 1000 per environment. `activityHistoryRetentionDays` (default: 30) and `activityHistoryMaxEntries` (default: 1000) in Settings decide this. The same job as for the Event Log does the cleanup.

## Jobs: work that runs at fixed times

Arcane holds work that runs at fixed times as jobs: update monitoring, automatic updates, cleanup, health checks, and so on. List them with `arcane-cli jobs list`. Jobs exist per agent.

```console
$ arcane-cli jobs list --agent 0 --json | jq -r '.jobs[] | [.id, .schedule, (if .enabled then "enabled" else "disabled" end)] | @tsv'
analytics-heartbeat	automatic (checked hourly; sent once per 24h)	enabled
auto-heal	*/5 * * * *	disabled
auto-patch	0 3 * * *	disabled
auto-update	0 0 * * *	disabled
docker-client-refresh	*/5 * * * *	enabled
environment-health:0	*/2 * * * *	enabled
event-cleanup	0 */6 * * *	enabled
expired-sessions-cleanup	0 0 * * *	enabled
filesystem-watcher	continuous	enabled
image-polling	0 * * * *	enabled
ldap-sync	0 * * * *	disabled
scheduled-prune	0 0 * * *	disabled
upgrade-log-cleanup	15 * * * *	enabled
vulnerability-risk		enabled
vulnerability-scan	0 0 * * *	disabled
```

These are disabled by default: `auto-update` (automatic updates), `auto-heal` (restarting unhealthy containers), `auto-patch` (automatic image patching), `scheduled-prune` (scheduled prune), `vulnerability-scan` (vulnerability scanning), and `ldap-sync`. The switch that enables each of them is on the Settings screen. Of these, automatic updates are covered in [Detect image updates and apply them](../updates/README.md), and prune in [Remove unused items](../images/prune.md).

`analytics-heartbeat` is enabled by default. It checks every hour and sends anonymous usage statistics once every 24 hours. [Connections Arcane makes on its own](../ops/privacy.md) explains how to stop it.

To run a job right now without waiting, pass the job's ID to `jobs run`.

```console
$ arcane-cli jobs run event-cleanup --agent 0

  ✓ Job accepted
  Run ID             2c0c459e-5e01-45a8-aac1-35b3de8e2d05
  Status             queued
```

A job run is also recorded as an activity (the type is `job_run`; confirmed in the source). To change a schedule, edit a `…Interval` setting such as `autoUpdateInterval` or `eventCleanupInterval` on the Settings screen or with `arcane-cli settings set`. `jobs schedules update` can change only three: the agent health check, the event cleanup, and the cleanup of expired sessions.

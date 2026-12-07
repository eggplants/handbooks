# Job / CronJob: run work that finishes

A Deployment is a resource that keeps an application running that does not end. It is not suited to work that finishes, such as migrating data or producing a report. Such work needs the Pod to stop when the work ends, success to be recorded, and a retry on failure. A Job runs this kind of work, and a CronJob creates Jobs at set times.

## Job: run once

Pass `kubectl create job` an image and the command to run in the container, and it creates a Job.

```console
$ kubectl create job hello --image=busybox:1.37 -- echo hello
job.batch/hello created
$ kubectl get job hello
NAME    STATUS     COMPLETIONS   DURATION   AGE
hello   Complete   1/1           3s         3s
$ kubectl get pods
NAME          READY   STATUS      RESTARTS   AGE
hello-9jwjq   0/1     Completed   0          3s
$ kubectl logs job/hello
hello
```

`1/1` in `COMPLETIONS` means that one run has succeeded out of the one that must succeed. The Pod stays in the `Completed` state. So that you can read its logs, the Pod is not deleted automatically when the Job finishes.

In a manifest, you can set the number of runs, how many run at once, and the number of retries.

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: count
spec:
  completions: 4
  parallelism: 2
  backoffLimit: 3
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: app
          image: busybox:1.37
          args: [sh, -c, "echo $HOSTNAME; sleep 3"]
```

| Key | Meaning | Default |
|---|---|---|
| `completions` | The number of Pods that must succeed | 1 |
| `parallelism` | The number of Pods that may run at once | 1 |
| `backoffLimit` | The number of retries before the Job is considered failed and stopped | 6 |

The `restartPolicy` of a Job's Pod must be `Never` or `OnFailure`. You cannot choose `Always`. With `Never`, the failed Pod is left in place and the retry runs in a new Pod. With `OnFailure`, the retry restarts the container inside the same Pod.

```console
$ kubectl apply -f count.yaml
job.batch/count created
$ kubectl get job count
NAME    STATUS     COMPLETIONS   DURATION   AGE
count   Complete   4/4           12s        12s
```

## A failed Job

Create a Job whose command fails. Set `backoffLimit: 1` so that there is at most one retry.

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: fail
spec:
  backoffLimit: 1
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: app
          image: busybox:1.37
          args: [sh, -c, "echo broken; exit 1"]
```

```console
$ kubectl apply -f fail.yaml
job.batch/fail created
$ kubectl get job fail
NAME   STATUS   COMPLETIONS   DURATION   AGE
fail   Failed   0/1           13s        13s
$ kubectl get pods -l job-name=fail
NAME         READY   STATUS   RESTARTS   AGE
fail-krwjc   0/1     Error    0          3s
fail-zvwhg   0/1     Error    0          13s
$ kubectl describe job fail | sed -n '/^Events:/,$p'
Events:
  Type     Reason                Age   From            Message
  ----     ------                ----  ----            -------
  Normal   SuccessfulCreate      13s   job-controller  Created pod: fail-zvwhg
  Normal   SuccessfulCreate      3s    job-controller  Created pod: fail-krwjc
  Warning  BackoffLimitExceeded  0s    job-controller  Job has reached the specified backoff limit
```

Two failed Pods remain, and `Events` says that the limit on retries was exceeded. Retries do not happen immediately, and the wait grows each time one fails.

A finished Job and its Pods are not deleted automatically. If you write a number of seconds in `ttlSecondsAfterFinished`, the Job and its Pods are deleted that many seconds after the Job finishes.

## CronJob: run at set times

A CronJob creates a Job at the times written in `schedule`. Create a CronJob that prints the date and time every minute.

```console
$ kubectl create cronjob tick --image=busybox:1.37 --schedule='* * * * *' -- date
cronjob.batch/tick created
$ kubectl get cronjob tick
NAME   SCHEDULE    TIMEZONE   SUSPEND   ACTIVE   LAST SCHEDULE   AGE
tick   * * * * *   <none>     False     0        <none>          0s
```

`schedule` uses the cron syntax: five fields, `minute hour day month weekday`, separated by spaces. `*` stands for every value. `* * * * *` is every minute, and `0 3 * * *` is every day at 3:00. Unless you specify `spec.timeZone`, the time is interpreted in the time zone of kube-controller-manager.

Wait for the first run.

```console
$ kubectl get cronjob tick
NAME   SCHEDULE    TIMEZONE   SUSPEND   ACTIVE   LAST SCHEDULE   AGE
tick   * * * * *   <none>     False     1        1s              65s
$ kubectl get jobs
NAME            STATUS     COMPLETIONS   DURATION   AGE
count           Complete   4/4           12s        90s
fail            Failed     0/1           78s        78s
hello           Complete   1/1           3s         93s
tick-29943434   Complete   1/1           3s         61s
tick-29943435   Running    0/1           1s         1s
```

`LAST SCHEDULE` shows the time since a Job was last created. The name of a Job that a CronJob creates is the CronJob's name followed by a number determined from the scheduled time. You read a Job's output with `kubectl logs`.

```console
$ kubectl logs job.batch/tick-29943434
Mon Dec  7 01:14:00 UTC 2026
```

To run it without waiting for the schedule, create a Job from the CronJob.

```console
$ kubectl create job tick-manual --from=cronjob/tick
job.batch/tick-manual created
```

You can adjust a CronJob's behavior with the following keys.

| Key | Meaning | Default |
|---|---|---|
| `concurrencyPolicy` | What to do with a new Job when the previous Job has not finished. `Allow` (run them overlapping), `Forbid` (do not create it), `Replace` (stop the previous Job and create the new one) | `Allow` |
| `suspend` | If `true`, do not create new Jobs | `false` |
| `successfulJobsHistoryLimit` | The number of successful Jobs to keep | 3 |
| `failedJobsHistoryLimit` | The number of failed Jobs to keep | 1 |

To stop it temporarily, set `suspend` to `true`.

```console
$ kubectl patch cronjob tick -p '{"spec":{"suspend":true}}'
cronjob.batch/tick patched
$ kubectl get cronjob tick
NAME   SCHEDULE    TIMEZONE   SUSPEND   ACTIVE   LAST SCHEDULE   AGE
tick   * * * * *   <none>     True      1        1s              65s
```

`SUSPEND` is now `True`. For the scheduled times that passed while the CronJob was suspended, if you have not set `startingDeadlineSeconds`, only the most recent of the missed runs runs immediately when you resume.

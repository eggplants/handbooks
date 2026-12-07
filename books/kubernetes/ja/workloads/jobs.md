# Job / CronJob: 終わる処理を動かす

Deployment は終わらないアプリケーションを動かし続けるリソースである。データの移行や、レポートの作成のように、終わる処理には向かない。終わったら Pod を止めて、成功を記録し、失敗したら再試行する。そうした処理を動かすのが Job で、決まった時刻に Job を作るのが CronJob である。

## Job: 一度だけ動かす

`kubectl create job` に、イメージと、コンテナで動かすコマンドを渡して Job を作る。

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

`COMPLETIONS` の `1/1` は成功すべき 1 回のうち、1 回が成功したことを表す。Pod は `Completed` の状態で残る。ログを読めるように、Job が終わっても Pod は自動では消えない。

マニフェストで書くと、実行する回数や、同時に動かす数、再試行の回数を決められる。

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

| キー | 意味 | 既定値 |
|---|---|---|
| `completions` | 成功すべき Pod の数 | 1 |
| `parallelism` | 同時に動かしてよい Pod の数 | 1 |
| `backoffLimit` | 失敗とみなして Job を止めるまでの、再試行の回数 | 6 |

Job の Pod の `restartPolicy` は `Never` か `OnFailure` にする。`Always` は選べない。`Never` では、失敗した Pod を残して、新しい Pod で再試行する。`OnFailure` では、同じ Pod の中で、コンテナを再起動して再試行する。

```console
$ kubectl apply -f count.yaml
job.batch/count created
$ kubectl get job count
NAME    STATUS     COMPLETIONS   DURATION   AGE
count   Complete   4/4           12s        12s
```

## 失敗した Job

コマンドが失敗する Job を作る。`backoffLimit: 1` にして、再試行は 1 回までにする。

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

失敗した Pod が 2 つ残っていて、`Events` には、再試行の上限を超えたことが書かれている。再試行はすぐには行われず、失敗するたびに待ち時間が延びる。

終わった Job と Pod は自動では消えない。`ttlSecondsAfterFinished` に秒数を書くと、Job が終わってから、その秒数のあとに、Job と Pod が消える。

## CronJob: 決まった時刻に動かす

CronJob は `schedule` に書いた時刻に、Job を作る。1 分ごとに日時を表示する CronJob を作る。

```console
$ kubectl create cronjob tick --image=busybox:1.37 --schedule='* * * * *' -- date
cronjob.batch/tick created
$ kubectl get cronjob tick
NAME   SCHEDULE    TIMEZONE   SUSPEND   ACTIVE   LAST SCHEDULE   AGE
tick   * * * * *   <none>     False     0        <none>          0s
```

`schedule` は、cron の書き方で、`分 時 日 月 曜日` の 5 つの欄を空白で区切る。`*` は、すべての値を表す。`* * * * *` は毎分、`0 3 * * *` は毎日 3 時 0 分である。時刻は `spec.timeZone` で指定しない限り、kube-controller-manager のタイムゾーンで解釈される。

最初の実行を待つ。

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

`LAST SCHEDULE` に、最後に Job を作ってからの時間が出る。CronJob が作る Job の名前は、CronJob の名前に、予定時刻から決まる数字が付く。Job の出力は `kubectl logs` で読む。

```console
$ kubectl logs job.batch/tick-29943434
Mon Dec  7 01:14:00 UTC 2026
```

予定を待たずに実行するには、CronJob から Job を作る。

```console
$ kubectl create job tick-manual --from=cronjob/tick
job.batch/tick-manual created
```

CronJob は次の項目で挙動を調整できる。

| キー | 意味 | 既定値 |
|---|---|---|
| `concurrencyPolicy` | 前の Job が終わっていないとき、新しい Job をどうするか。`Allow`（重ねて実行する）、`Forbid`（作らない）、`Replace`（前の Job を止めて作る） | `Allow` |
| `suspend` | `true` なら、新しい Job を作らない | `false` |
| `successfulJobsHistoryLimit` | 残しておく、成功した Job の数 | 3 |
| `failedJobsHistoryLimit` | 残しておく、失敗した Job の数 | 1 |

一時的に止めるには、`suspend` を `true` にする。

```console
$ kubectl patch cronjob tick -p '{"spec":{"suspend":true}}'
cronjob.batch/tick patched
$ kubectl get cronjob tick
NAME   SCHEDULE    TIMEZONE   SUSPEND   ACTIVE   LAST SCHEDULE   AGE
tick   * * * * *   <none>     True      1        1s              65s
```

`SUSPEND` が `True` になった。止めているあいだに過ぎた予定時刻の分は、再開したときに、`startingDeadlineSeconds` を決めていなければ、見逃した分のうち直近の 1 回だけがすぐ実行される。

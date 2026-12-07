# `kubectl rollout`: rolling updates and rollbacks

You want to upgrade nginx. If you stop all the Pods and then recreate them, the service is down in the meantime. A Deployment replaces Pods by gradually adding new ones and gradually removing old ones. This method is called a rolling update. A record of each replacement stays as a revision, so you can go back to the previous version when something goes wrong.

## Updating the image

First, run three Pods of nginx 1.28.

```console
$ kubectl create deployment web --image=nginx:1.28 --replicas=3
deployment.apps/web created
```

`kubectl set image` changes the container's image to 1.29. `nginx=nginx:1.29` is in the form `container name=image`. `kubectl create deployment` creates the container with the name `nginx`, taken from the image name.

```console
$ kubectl set image deployment/web nginx=nginx:1.29
deployment.apps/web image updated
$ kubectl rollout status deployment/web
Waiting for deployment "web" rollout to finish: 1 out of 3 new replicas have been updated...
Waiting for deployment "web" rollout to finish: 1 out of 3 new replicas have been updated...
Waiting for deployment "web" rollout to finish: 1 out of 3 new replicas have been updated...
Waiting for deployment "web" rollout to finish: 2 out of 3 new replicas have been updated...
Waiting for deployment "web" rollout to finish: 2 out of 3 new replicas have been updated...
Waiting for deployment "web" rollout to finish: 2 out of 3 new replicas have been updated...
Waiting for deployment "web" rollout to finish: 1 old replicas are pending termination...
Waiting for deployment "web" rollout to finish: 1 old replicas are pending termination...
Waiting for deployment "web" rollout to finish: 1 old replicas are pending termination...
Waiting for deployment "web" rollout to finish: 1 old replicas are pending termination...
deployment "web" successfully rolled out
```

`kubectl rollout status` shows progress until the replacement finishes and exits when it does. You can see the new Pods increase one at a time and the old Pods decrease.

After the update there are two ReplicaSets. The old ReplicaSet remains with 0 Pods.

```console
$ kubectl get replicasets
NAME             DESIRED   CURRENT   READY   AGE
web-689b9bdbdd   3         3         3       1s
web-6f9bcdc979   0         0         0       2s
```

A new ReplicaSet is created only when `spec.template` changes, as it does with the image. Changing `replicas` only changes the number in the existing ReplicaSet.

## `maxSurge` / `maxUnavailable`: set the speed of the replacement

`spec.strategy` determines how the replacement proceeds. The default `type` is `RollingUpdate`, and `maxSurge` and `maxUnavailable` give some slack in the number of Pods during the replacement.

| Key | Meaning | Default |
|---|---|---|
| `maxSurge` | The number of Pods that may be created at the same time beyond the desired number | 25% |
| `maxUnavailable` | The number of Pods that may be unavailable at the same time | 25% |

A percentage is converted to a number of Pods. `maxSurge` is rounded up, and `maxUnavailable` is rounded down. With three Pods, `maxSurge` becomes 1 and `maxUnavailable` becomes 0. So the update proceeds in this order: first add one new Pod, then, once it is ready, remove one old Pod. The "1 out of 3 new replicas have been updated" line in the output during the update shows the number of updated new Pods growing to one, then two, in this order.

If you set `type` to `Recreate`, all the old Pods are stopped before the new Pods are created. There is downtime, but you use this method for applications that must not run the old and new versions at the same time.

## `kubectl rollout history`: see the history

`kubectl rollout history` lists the revisions. `CHANGE-CAUSE` can hold the reason for an update. You set the reason with the Deployment's `kubernetes.io/change-cause` annotation.

```console
$ kubectl rollout history deployment/web
deployment.apps/web
REVISION  CHANGE-CAUSE
1         <none>
2         <none>
$ kubectl annotate deployment/web kubernetes.io/change-cause='Update nginx to 1.29'
deployment.apps/web annotated
$ kubectl rollout history deployment/web
deployment.apps/web
REVISION  CHANGE-CAUSE
1         <none>
2         Update nginx to 1.29
```

The reason you set becomes the `CHANGE-CAUSE` of the latest revision at that moment. If you do not set it again at each update, the new revision also carries the previous reason as it is. You can see the contents of a revision with `--revision`.

```console
$ kubectl rollout history deployment/web --revision=1 | head -n 8
deployment.apps/web with revision #1
Pod Template:
  Labels:	app=web
	pod-template-hash=6f9bcdc979
  Containers:
   nginx:
    Image:	nginx:1.28
    Port:	<none>
```

## When an update stalls

Try making an update fail by specifying an image that does not exist.

```console
$ kubectl set image deployment/web nginx=nginx:no-such-tag
deployment.apps/web image updated
$ kubectl annotate deployment/web kubernetes.io/change-cause='Specify a tag that does not exist' --overwrite
deployment.apps/web annotated
$ kubectl rollout status deployment/web --timeout=20s
Waiting for deployment "web" rollout to finish: 1 out of 3 new replicas have been updated...
error: timed out waiting for the condition
$ kubectl get pods
NAME                   READY   STATUS             RESTARTS   AGE
web-689b9bdbdd-4ktpc   1/1     Running            0          21s
web-689b9bdbdd-gj49f   1/1     Running            0          21s
web-689b9bdbdd-jbcfc   1/1     Running            0          21s
web-bd94b4874-wd7j7    0/1     ImagePullBackOff   0          20s
```

The new Pod cannot pull the image and is stuck in `ImagePullBackOff`. `kubectl rollout status` ended with an error after the deadline passed. The three old Pods remain `Running`. By default `maxUnavailable` is 0, so old Pods are not stopped until the new Pod is ready, and even though the update has stalled, the three Pods keep responding.

To go back to the previous version, use `kubectl rollout undo`.

```console
$ kubectl rollout undo deployment/web
deployment.apps/web rolled back
$ kubectl rollout status deployment/web
deployment "web" successfully rolled out
$ kubectl rollout history deployment/web
deployment.apps/web
REVISION  CHANGE-CAUSE
1         <none>
3         Specify a tag that does not exist
4         Update nginx to 1.29
```

`undo` applies the `template` of the previous revision as a new revision. In the history, the revision you rolled back to appears with a new number. Here revision 2 becomes 4, and the reason for revision 2 comes along with it. With `--to-revision`, you can choose which revision to go back to.

## `kubectl rollout restart` / `pause`: other operations

`kubectl rollout restart` writes the restart time to an annotation in the `template` and replaces the Pods while leaving the image and other settings as they are. You use it when you want the Pods to reread their configuration. Right after the replacement finishes, the old Pods remain in the list for a while in the `Terminating` or `Completed` state.

```console
$ kubectl rollout restart deployment/web
deployment.apps/web restarted
$ kubectl get pods
NAME                   READY   STATUS        RESTARTS   AGE
web-689b9bdbdd-4ktpc   0/1     Completed     0          23s
web-689b9bdbdd-jbcfc   1/1     Terminating   0          23s
web-7f4766d6df-7cw9l   1/1     Running       0          1s
web-7f4766d6df-nxcjq   1/1     Running       0          1s
web-7f4766d6df-sl47t   1/1     Running       0          2s
```

`kubectl rollout pause` pauses the update. While it is paused, you can change the `template` several times, and `kubectl rollout resume` applies the changes together as a single update.

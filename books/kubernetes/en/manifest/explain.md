# `kubectl explain` / `kubectl api-resources`: look up how to write a manifest

When you write manifests, questions come up. Was this item named `imagePullPolicy`? Is this value a string or a number? You do not have to go looking for documentation, because you can ask the cluster. The API server publishes the resource kinds it handles and the definition of each field.

## `kubectl api-resources`: what resources exist

`kubectl api-resources` lists the resource kinds that the API server handles. A k3s cluster has many kinds, so only the first few lines are shown.

```console
$ kubectl api-resources | head -n 14
NAME                                SHORTNAMES         APIVERSION                        NAMESPACED   KIND
bindings                                               v1                                true         Binding
componentstatuses                   cs                 v1                                false        ComponentStatus
configmaps                          cm                 v1                                true         ConfigMap
endpoints                           ep                 v1                                true         Endpoints
events                              ev                 v1                                true         Event
limitranges                         limits             v1                                true         LimitRange
namespaces                          ns                 v1                                false        Namespace
nodes                               no                 v1                                false        Node
persistentvolumeclaims              pvc                v1                                true         PersistentVolumeClaim
persistentvolumes                   pv                 v1                                false        PersistentVolume
pods                                po                 v1                                true         Pod
podtemplates                                           v1                                true         PodTemplate
replicationcontrollers              rc                 v1                                true         ReplicationController
```

The columns mean the following.

| Column | Content |
|---|---|
| `NAME` | The name of the resource (plural) that you pass to `kubectl get` |
| `SHORTNAMES` | Short names. `po` stands for `pods`, and `deploy` for `deployments` |
| `APIVERSION` | The value you write in the manifest's `apiVersion` |
| `NAMESPACED` | `true` for a resource that belongs to a namespace, and `false` for one that does not, such as a node |
| `KIND` | The value you write in the manifest's `kind` |

`--api-group` narrows the list by API group. The `apps` group, which Deployments and StatefulSets belong to, looks like this.

```console
$ kubectl api-resources --api-group=apps
NAME                  SHORTNAMES   APIVERSION   NAMESPACED   KIND
controllerrevisions                apps/v1      true         ControllerRevision
daemonsets            ds           apps/v1      true         DaemonSet
deployments           deploy       apps/v1      true         Deployment
replicasets           rs           apps/v1      true         ReplicaSet
statefulsets          sts          apps/v1      true         StatefulSet
```

Resource kinds that k3s or software you install later adds also appear in the same list. For example, k3s adds `HelmChart`, which manages Helm charts.

```console
$ kubectl api-resources --api-group=helm.cattle.io
NAME               SHORTNAMES   APIVERSION          NAMESPACED   KIND
helmchartconfigs   hcc          helm.cattle.io/v1   true         HelmChartConfig
helmcharts         hc           helm.cattle.io/v1   true         HelmChart
```

`--namespaced=false` prints only the resources that do not belong to a namespace. `-o name` prints only the names.

```console
$ kubectl api-resources --namespaced=false -o name | head -n 4
componentstatuses
namespaces
nodes
persistentvolumes
```

## `kubectl explain`: look up fields

`kubectl explain` shows the meaning and type of a resource's fields. Follow the resource kind with `.` and the field to specify the place you want to look up.

```console
$ kubectl explain deployment.spec.replicas
GROUP:      apps
KIND:       Deployment
VERSION:    v1

FIELD: replicas <integer>


DESCRIPTION:
    Number of desired pods. This is a pointer to distinguish between explicit
    zero and not specified. Defaults to 1.
```

The headings `GROUP`, `KIND`, and `VERSION` correspond to the manifest's `apiVersion` (`apps/v1`) and `kind` (`Deployment`). `<integer>` in `FIELD` is the field's type. The descriptive text comes from the definitions that the API server holds.

When a field is nested further, the child fields are listed under `FIELDS`. Follow the child items and specify them further with `.`.

```console
$ kubectl explain deployment.spec.strategy.rollingUpdate
GROUP:      apps
KIND:       Deployment
VERSION:    v1

FIELD: rollingUpdate <RollingUpdateDeployment>


DESCRIPTION:
    Rolling update config params. Present only if DeploymentStrategyType =
    RollingUpdate.
    Spec to control the desired behavior of rolling update.

FIELDS:
  maxSurge	<IntOrString>
    The maximum number of pods that can be scheduled above the desired number of
    pods. Value can be an absolute number (ex: 5) or a percentage of desired
    pods (ex: 10%). This can not be 0 if MaxUnavailable is 0. Absolute number is
    calculated from percentage by rounding up. Defaults to 25%. Example: when
    this is set to 30%, the new ReplicaSet can be scaled up immediately when the
    rolling update starts, such that the total number of old and new pods do not
    exceed 130% of desired pods. Once old pods have been killed, new ReplicaSet
    can be scaled up further, ensuring that total number of pods running at any
    time during the update is at most 130% of desired pods.

  maxUnavailable	<IntOrString>
    The maximum number of pods that can be unavailable during the update. Value
    can be an absolute number (ex: 5) or a percentage of desired pods (ex: 10%).
    Absolute number is calculated from percentage by rounding down. This can not
    be 0 if MaxSurge is 0. Defaults to 25%. Example: when this is set to 30%,
    the old ReplicaSet can be scaled down to 70% of desired pods immediately
    when the rolling update starts. Once new pods are ready, old ReplicaSet can
    be scaled down further, followed by scaling up the new ReplicaSet, ensuring
    that the total number of pods available at all times during the update is at
    least 70% of desired pods.
```

`--recursive` prints the descendant fields as a list without descriptions. It suits the case where you want to grasp the overall shape of a manifest.

```console
$ kubectl explain deployment.spec.strategy --recursive
GROUP:      apps
KIND:       Deployment
VERSION:    v1

FIELD: strategy <DeploymentStrategy>


DESCRIPTION:
    The deployment strategy to use to replace existing pods with new ones.
    DeploymentStrategy describes how to replace existing pods with new ones.

FIELDS:
  rollingUpdate	<RollingUpdateDeployment>
    maxSurge	<IntOrString>
    maxUnavailable	<IntOrString>
  type	<string>
  enum: Recreate, RollingUpdate
$ kubectl explain pod.spec.containers.ports --recursive
KIND:       Pod
VERSION:    v1

FIELD: ports <[]ContainerPort>


DESCRIPTION:
    List of ports to expose from the container. Not specifying a port here DOES
    NOT prevent that port from being exposed. Any port which is listening on the
    default "0.0.0.0" address inside a container will be accessible from the
    network. Modifying this array with strategic merge patch may corrupt the
    data. For more information See
    https://github.com/kubernetes/kubernetes/issues/108255. Cannot be updated.
    ContainerPort represents a network port in a single container.

FIELDS:
  containerPort	<integer> -required-
  hostIP	<string>
  hostPort	<integer>
  name	<string>
  protocol	<string>
  enum: SCTP, TCP, UDP
```

Types with `[]`, such as `<[]ContainerPort>`, are lists. A field marked `-required-` after its type must be written in the manifest.

The answers from `kubectl explain` match the version of the cluster you are connected to. In a cluster of a different version, fields may be added or removed. When you take a manifest from your machine to another cluster, you can also check it with `kubectl explain`.

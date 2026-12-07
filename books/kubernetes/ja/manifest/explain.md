# `kubectl explain` / `kubectl api-resources`: 書き方を調べる

マニフェストを書いていると、「この項目の名前は `imagePullPolicy` だったか」「この値は文字列か数値か」といった疑問が出る。ドキュメントを探しに行かなくても、クラスターに尋ねれば答えが得られる。API サーバーは、自分が扱えるリソースの種類と、各フィールドの定義を公開しているからである。

## `kubectl api-resources`: どんなリソースがあるか

`kubectl api-resources` は、API サーバーが扱えるリソースの種類を一覧にする。k3s のクラスターには多くの種類があるので、先頭の数行だけを示す。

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

列の意味は次のとおりである。

| 列 | 内容 |
|---|---|
| `NAME` | `kubectl get` に渡すリソースの名前（複数形） |
| `SHORTNAMES` | 短縮名。`po` で `pods`、`deploy` で `deployments` を指せる |
| `APIVERSION` | マニフェストの `apiVersion` に書く値 |
| `NAMESPACED` | 名前空間に属するリソースなら `true`。ノードのように属さないものは `false` |
| `KIND` | マニフェストの `kind` に書く値 |

`--api-group` で API グループを絞れる。Deployment や StatefulSet が属する `apps` グループは、次のとおりである。

```console
$ kubectl api-resources --api-group=apps
NAME                  SHORTNAMES   APIVERSION   NAMESPACED   KIND
controllerrevisions                apps/v1      true         ControllerRevision
daemonsets            ds           apps/v1      true         DaemonSet
deployments           deploy       apps/v1      true         Deployment
replicasets           rs           apps/v1      true         ReplicaSet
statefulsets          sts          apps/v1      true         StatefulSet
```

k3s や、のちに入れるソフトウェアが足したリソースの種類も、同じ一覧に現れる。たとえば k3s は Helm のチャートを管理する `HelmChart` を追加している。

```console
$ kubectl api-resources --api-group=helm.cattle.io
NAME               SHORTNAMES   APIVERSION          NAMESPACED   KIND
helmchartconfigs   hcc          helm.cattle.io/v1   true         HelmChartConfig
helmcharts         hc           helm.cattle.io/v1   true         HelmChart
```

`--namespaced=false` を付けると、名前空間に属さないリソースだけを出す。`-o name` は、名前だけを出す。

```console
$ kubectl api-resources --namespaced=false -o name | head -n 4
componentstatuses
namespaces
nodes
persistentvolumes
```

## `kubectl explain`: フィールドを調べる

`kubectl explain` は、リソースのフィールドの意味と型を表示する。リソースの種類に、`.` でフィールドを続けて、調べたい場所を指定する。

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

見出しの `GROUP`、`KIND`、`VERSION` はマニフェストの `apiVersion`（`apps/v1`）と `kind`（`Deployment`）に対応する。`FIELD` の `<integer>` がフィールドの型である。説明の文章は、API サーバーが持っている定義の文章で、英語で表示される。

フィールドがさらに入れ子になっているときは、子のフィールドが `FIELDS` に並ぶ。子の項目をたどって、`.` でさらに指定する。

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

`--recursive` を付けると、子孫のフィールドを、説明なしの一覧で出す。マニフェストの全体像をつかみたいときに向く。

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

型の `<[]ContainerPort>` のように、`[]` が付いているものはリストである。型の `-required-` が付いたフィールドは、マニフェストに書かなければならない。

`kubectl explain` の答えは接続しているクラスターのバージョンに合う。別のバージョンのクラスターでは、フィールドが増えたり、なくなったりする。手元に置いたマニフェストを別のクラスターに持っていくときも、`kubectl explain` で確かめられる。

# Declaring state with manifests

`kubectl create deployment` and `kubectl scale` give a result immediately, so they are handy for trying things out. But if someone later asks, "What settings was this cluster's Deployment created with?", the answer exists only inside the cluster. To recreate the same thing in another cluster, or to have someone review a change, you need to write the state in a file. A file that holds a state like this is called a manifest.

You write manifests in YAML (or JSON). When you pass one to `kubectl apply`, the state you wrote becomes the cluster's desired state.

![When you apply a manifest's spec, the cluster writes the current state into status](../images/spec-status.svg)

## The structure of a manifest

Here is a manifest for a Deployment that runs two nginx Pods.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:1.29
```

There are four top-level keys that you write yourself (`status` is written by Kubernetes).

| Key | Content |
|---|---|
| `apiVersion` | The API group and version that the resource kind belongs to. A Deployment is `apps/v1`. Resources that have no group, such as Pod and Service, use `v1` |
| `kind` | The kind of resource |
| `metadata` | Information that identifies the resource, such as its name, namespace, and labels |
| `spec` | The desired state. What you write depends on the `kind` |

In a Deployment's `spec`, you write the number of Pods (`replicas`), the condition for selecting Pods (`selector`), and the template for the Pods to create (`template`). The contents of `template` have the same form as the `metadata` and `spec` of a Pod manifest.

## Applying the state you wrote and reading it back

`kubectl apply -f` applies a file. You can read back the result as YAML with `kubectl get -o yaml`.

```console
$ kubectl apply -f web.yaml
deployment.apps/web created
$ kubectl get deployment web -o yaml | sed -n '/^spec:/,$p'
spec:
  progressDeadlineSeconds: 600
  replicas: 2
  revisionHistoryLimit: 10
  selector:
    matchLabels:
      app: web
  strategy:
    rollingUpdate:
      maxSurge: 25%
      maxUnavailable: 25%
    type: RollingUpdate
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
      - image: nginx:1.29
        imagePullPolicy: IfNotPresent
        name: nginx
        resources: {}
        terminationMessagePath: /dev/termination-log
        terminationMessagePolicy: File
      dnsPolicy: ClusterFirst
      restartPolicy: Always
      schedulerName: default-scheduler
      securityContext: {}
      terminationGracePeriodSeconds: 30
status:
  availableReplicas: 2
  conditions:
  - lastTransitionTime: "2026-12-07T01:08:48Z"
    lastUpdateTime: "2026-12-07T01:08:48Z"
    message: Deployment has minimum availability.
    reason: MinimumReplicasAvailable
    status: "True"
    type: Available
  - lastTransitionTime: "2026-12-07T01:08:48Z"
    lastUpdateTime: "2026-12-07T01:08:48Z"
    message: ReplicaSet "web-689b9bdbdd" has successfully progressed.
    reason: NewReplicaSetAvailable
    status: "True"
    type: Progressing
  observedGeneration: 1
  readyReplicas: 2
  replicas: 2
  terminatingReplicas: 0
  updatedReplicas: 2
```

The YAML you read back has items added that you did not write in `spec`. You did not write `strategy` or `revisionHistoryLimit`, so Kubernetes filled in the defaults. `status` is the part where Kubernetes writes the current state, and you can read from it that two of the two Pods are ready.

## How to write YAML

YAML expresses nesting with indentation (spaces; tabs are not allowed) and is written by combining `key: value` pairs with lists whose lines start with `-`. Everything from `#` to the end of the line is a comment. When you write several resources in one file, separate them with a line that contains only `---`.

**The type of a value you write must match the type that Kubernetes expects.** The value of an environment variable must be a string, so if you write `value: 80` meaning a number, you get an error. To make it a string, put quotes around it, as in `value: "80"`.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: env-test
spec:
  containers:
    - name: nginx
      image: nginx:1.29
      env:
        - name: PORT
          value: 80
```

```console
$ kubectl apply -f pod-env.yaml
Error from server (BadRequest): error when creating "pod-env.yaml": Pod in version "v1" cannot be handled as a Pod: json: cannot unmarshal number into Go struct field EnvVar.spec.containers.env.value of type string
```

The end of the error message says that `value` is a number, not a string. Words that YAML reads as booleans, such as `true` and `yes`, also need quotes when you want to pass them as strings.

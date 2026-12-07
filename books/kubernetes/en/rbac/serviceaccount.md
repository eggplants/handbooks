# ServiceAccount and Role: give a Pod permissions

An application running in a Pod sometimes calls the cluster's API: for example, a tool that reads the list of Pods in the same namespace. A ServiceAccount is how you tell the API server who that application is.

## ServiceAccount

A ServiceAccount is an account for the API that you assign to a Pod. It is created per namespace, and a Pod chooses which one to use with `spec.serviceAccountName`. If you omit it, the `default` ServiceAccount in the namespace is used.

When the kubelet starts a Pod, it creates a time-limited token for the ServiceAccount and mounts it at `/var/run/secrets/kubernetes.io/serviceaccount/` inside the Pod. The application puts this token in the `Authorization` header when it calls the API server. The API server treats the request as coming from the user `system:serviceaccount:NAMESPACE:NAME`.

The `default` ServiceAccount has no permission to read or write resources at first. You write the permissions you need in a Role and bind them with a RoleBinding.

## Creating a Role and a RoleBinding

Create permissions that only let you list and read the Pods in the `default` namespace. Name the ServiceAccount `reader` and the Role `pod-reader`.

```console
$ kubectl create serviceaccount reader
serviceaccount/reader created
$ kubectl create role pod-reader --verb=get,list --resource=pods
role.rbac.authorization.k8s.io/pod-reader created
$ kubectl create rolebinding reader-pods --role=pod-reader --serviceaccount=default:reader
rolebinding.rbac.authorization.k8s.io/reader-pods created
```

`--verb` is the operation to allow, and `--resource` is the target resource. Written as a manifest, it looks like this.

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: pod-reader
rules:
  - apiGroups: [""]
    resources: [pods]
    verbs: [get, list]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: reader-pods
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: pod-reader
subjects:
  - kind: ServiceAccount
    name: reader
    namespace: default
```

The empty string in `apiGroups` stands for the core resources that have no group (Pods, Services, and so on). For a Deployment, it is `apps`. `verbs` can hold `get`, `list`, `watch`, `create`, `update`, `patch`, `delete`, and so on.

## Calling the API from inside a Pod

Run a Pod that uses the `reader` ServiceAccount and call the API from inside it. Inside the cluster, you can reach the API server at `kubernetes.default.svc`. The token, and `ca.crt` for verifying the API server's certificate, are in the mounted directory.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: api-client
spec:
  serviceAccountName: reader
  containers:
    - name: app
      image: curlimages/curl
      args: [sleep, "3600"]
```

```console
$ kubectl apply -f api-pod.yaml
pod/api-client created
$ kubectl exec api-client -- ls /var/run/secrets/kubernetes.io/serviceaccount
ca.crt
namespace
token
```

Get the list of Pods. Show only the HTTP status code.

```console
$ kubectl exec api-client -- sh -c 'curl -s -o /dev/null -w "%{http_code}\n" --cacert /var/run/secrets/kubernetes.io/serviceaccount/ca.crt -H "Authorization: Bearer $(cat /var/run/secrets/kubernetes.io/serviceaccount/token)" https://kubernetes.default.svc/api/v1/namespaces/default/pods'
200
```

A 200 came back. What happens when you list the Secrets, which you did not allow?

```console
$ kubectl exec api-client -- sh -c 'curl -s --cacert /var/run/secrets/kubernetes.io/serviceaccount/ca.crt -H "Authorization: Bearer $(cat /var/run/secrets/kubernetes.io/serviceaccount/token)" https://kubernetes.default.svc/api/v1/namespaces/default/secrets'
{
  "kind": "Status",
  "apiVersion": "v1",
  "metadata": {},
  "status": "Failure",
  "message": "secrets is forbidden: User \"system:serviceaccount:default:reader\" cannot list resource \"secrets\" in API group \"\" in the namespace \"default\"",
  "reason": "Forbidden",
  "details": {
    "kind": "secrets"
  },
  "code": 403
}
```

It is `403 Forbidden`, and the message says who tried to do what to which resource and was refused. When you add permissions to RBAC, this message tells you the operation (`list`), the resource (`secrets`), the namespace, and the subject. The operation and resource correspond to the Role's `rules`, and the subject corresponds to the RoleBinding's `subjects`. Before you add anything, check that the operation is really needed.

## Narrowing permissions

A Pod that does not need to call the API does not need the token mounted either. If you write `automountServiceAccountToken: false` in a Pod or a ServiceAccount, the token is no longer mounted.

```yaml
spec:
  automountServiceAccountToken: false
```

A Role is valid only within one namespace. When you want to use the same permissions in several namespaces, write a ClusterRole and bind it in each namespace with a RoleBinding. A ClusterRole that comes with the cluster from the start, such as `view`, can be used the same way.

```console
$ kubectl create namespace dev
namespace/dev created
$ kubectl create rolebinding reader-view --clusterrole=view --serviceaccount=default:reader --namespace=dev
rolebinding.rbac.authorization.k8s.io/reader-view created
```

`reader` has the `view` permissions only within `dev`. It does not have them in `default` or in other namespaces.

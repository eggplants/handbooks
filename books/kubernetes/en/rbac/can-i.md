# `kubectl auth can-i`: check permissions

After you write a Role, you want to check that the permissions are what you intended. When you are told that you lack a permission, you want to know which permission you need. Running a Pod and calling the API takes effort. `kubectl auth can-i` asks the API server directly whether an operation is allowed.

## `kubectl auth can-i`: ask whether it is allowed

You check your own permissions in the form `kubectl auth can-i VERB RESOURCE`. The answer is `yes` or `no`.

```console
$ kubectl auth can-i create deployments
yes
$ kubectl auth can-i delete nodes
Warning: resource 'nodes' is not namespace scoped

yes
```

The k3s administrator's kubeconfig is allowed everything, so both answers are `yes`. If you check a resource that does not belong to a namespace, such as a node, a warning appears saying that namespaces are irrelevant. To check with a namespace specified, add `-n`.

## `--as`: ask as another user

If you pass the name of a user or ServiceAccount to `--as`, you can check that party's permissions. You write a ServiceAccount in the form `system:serviceaccount:NAMESPACE:NAME`. Create the same `reader` as on the previous page.

```console
$ kubectl create serviceaccount reader
serviceaccount/reader created
$ kubectl create role pod-reader --verb=get,list --resource=pods
role.rbac.authorization.k8s.io/pod-reader created
$ kubectl create rolebinding reader-pods --role=pod-reader --serviceaccount=default:reader
rolebinding.rbac.authorization.k8s.io/reader-pods created
$ kubectl auth can-i list pods --as=system:serviceaccount:default:reader
yes
$ kubectl auth can-i list secrets --as=system:serviceaccount:default:reader
no
$ kubectl auth can-i list pods --as=system:serviceaccount:default:reader --namespace=kube-system
no
```

`reader` can list the Pods in `default`, but it cannot read Secrets or read the Pods in `kube-system`. To use `--as`, you need the permission to impersonate other users (`impersonate`). Administrators have this permission.

## `--list`: list all permissions

`--list` prints all the permissions in the specified namespace as a table.

```console
$ kubectl auth can-i --list --as=system:serviceaccount:default:reader --namespace=default | head -n 7
Resources                                       Non-Resource URLs                      Resource Names   Verbs
selfsubjectreviews.authentication.k8s.io        []                                     []               [create]
selfsubjectaccessreviews.authorization.k8s.io   []                                     []               [create]
selfsubjectrulesreviews.authorization.k8s.io    []                                     []               [create]
clustertrustbundles.certificates.k8s.io         []                                     []               [get list watch]
pods                                            []                                     []               [get list]
                                                [/.well-known/openid-configuration/]   []               [get]
```

The first four lines are permissions allowed to all authenticated users, such as the API for checking your own permissions. The `pods` line is the permission from the Role you created.

## Reading the error when you are refused

An operation without permission fails with a `Forbidden` error.

```console
$ kubectl delete pod nothing --as=system:serviceaccount:default:reader
Error from server (Forbidden): pods "nothing" is forbidden: User "system:serviceaccount:default:reader" cannot delete resource "pods" in API group "" in the namespace "default"
```

The message shows `User` (who), `delete` (what), `resource "pods"` (on which resource), and `in the namespace "default"` (in which namespace). You can read from this message what permission to add ([ServiceAccount and Role: give a Pod permissions](serviceaccount.md)).

## Who has that permission

To find out why a user has a permission, look at the RoleBindings and ClusterRoleBindings. With `-o wide`, the bound Role and the subject appear.

```console
$ kubectl get rolebinding -o wide
NAME          ROLE              AGE   USERS   GROUPS   SERVICEACCOUNTS
reader-pods   Role/pod-reader   0s                     default/reader
```

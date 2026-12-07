# Access control

The cluster's API accepts the creation of a Pod and the reading of a Secret at the same entry point. If you allow it to everyone, anyone can rewrite everything in the cluster. Access control decides who is allowed to do what.

When the API server receives a request, it passes the request through three stages in order.

![A request is stored after it passes authentication, authorization, and admission](../images/api-access-flow.svg)

The first, authentication, checks who sent the request. It uses a client certificate, a token, or something similar. The next, authorization, checks whether that party may perform that operation. One authorization method is RBAC (role-based access control), which k3s uses by default. The last, admission, validates or rewrites the contents of a request that got through. If the request is refused at any of the three stages, it is not stored.

## Who you are speaking as

The kubeconfig that k3s creates holds a client certificate for the user `system:admin`. With `kubectl auth whoami`, you can check who the API server recognizes you as.

```console
$ kubectl auth whoami | head -n 3
ATTRIBUTE                                           VALUE
Username                                            system:admin
Groups                                              [system:masters system:authenticated]
```

The `system:masters` group is a group to which Kubernetes allows every operation without going through RBAC. If you hold this kubeconfig, you can operate everything in the cluster. Do not hand this permission to daily work or to applications. Give them only the permissions they need.

## RBAC resources

RBAC writes permissions with four resources.

| Resource | Content |
|---|---|
| Role | A list of permissions (which operations are allowed on which resources) that apply within one namespace |
| ClusterRole | A list of permissions for the whole cluster. It can also apply to resources that do not belong to a namespace, such as nodes |
| RoleBinding | Binds a Role or ClusterRole to a user, group, or ServiceAccount. The binding takes effect only within the namespace that holds the RoleBinding |
| ClusterRoleBinding | Binds a ClusterRole across the whole cluster |

You write permissions only in the allowing direction. There is no mechanism for writing a prohibition, and operations that are not written are not allowed.

The cluster comes with commonly used ClusterRoles from the start.

```console
$ kubectl get clusterrole cluster-admin admin edit view
NAME            CREATED AT
cluster-admin   2026-12-07T01:06:17Z
admin           2026-12-07T01:06:17Z
edit            2026-12-07T01:06:17Z
view            2026-12-07T01:06:17Z
```

| ClusterRole | Operations allowed |
|---|---|
| `cluster-admin` | Everything |
| `admin` | Almost everything within a namespace. It can also create Roles and RoleBindings |
| `edit` | Read and write for most resources within a namespace. It cannot create Roles or RoleBindings |
| `view` | Read-only for most resources within a namespace. It cannot read Secrets |

Permissions go to human users and to applications that run inside Pods. You give permissions to the latter with a ServiceAccount, which [ServiceAccount and Role: give a Pod permissions](serviceaccount.md) explains.

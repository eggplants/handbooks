# GitOps and Argo CD

In a workflow where you run `kubectl apply` by hand, who applied what and when remains only in the memory of the person who ran it. You also lose track of which version of the manifests in the repository the cluster's current state corresponds to. If someone changes something directly with `kubectl edit`, the repository and the cluster drift apart without anyone noticing.

GitOps is a way of working that keeps the desired state in a Git repository and treats Git as the single source of truth. You make changes by committing to Git. The history is kept, changes can be reviewed before they are merged, and if something goes wrong you can go back with `git revert`. The job of making the cluster match Git is done by a mechanism that runs inside the cluster.

Argo CD provides that mechanism. It is a declarative GitOps delivery tool for Kubernetes. It is developed at <https://github.com/argoproj/argo-cd>, written in Go, and licensed under the Apache License 2.0.

![Argo CD compares the manifests in Git with the current state of the cluster and syncs the difference](../images/gitops-flow.svg)

Argo CD runs inside the cluster and periodically fetches the Git repository. It compares the manifests it fetched with the resources that actually exist in the cluster and reports any difference. When it is told to sync (or when automatic sync is configured), it closes the difference and makes the cluster match Git. Unlike an approach where something outside runs `kubectl apply`, you do not have to hand the cluster's credentials to an external system such as CI. CI only commits the manifests.

## Argo CD terms

Using Argo CD comes down mostly to creating Application resources.

| Term | Meaning |
|---|---|
| Application | An Argo CD resource that says which manifests in Git to install into which namespace of which cluster |
| Sync | Applying the manifests in Git to the cluster |
| Sync Status | Whether Git and the cluster match. `Synced` if they match, `OutOfSync` if they differ |
| Health Status | Whether the resources installed in the cluster are working. `Healthy`, `Progressing`, `Degraded`, `Missing`, and so on |
| Project | A unit that groups Applications. You can restrict the Git repositories they may use and where they may install. `default` exists from the start |

Sync Status shows the difference between Git and the cluster, and Health Status shows how the resources are running. Even when the cluster has been updated exactly as in Git (`Synced`), the Application is not `Healthy` if some Pod cannot pull its image. Right after the sync, it shows `Progressing`, and if it does not move forward, it becomes `Degraded`.

The examples in this chapter use Argo CD 3.6.3 with the `default` project. The Git repository that holds the manifests is `http://192.168.100.30:3000/alice/config.git` on a Gitea server that runs locally. With other Git services such as GitHub, a public repository works the same way if you just change the URL. A private repository needs a separate step of registering the repository's credentials with Argo CD.

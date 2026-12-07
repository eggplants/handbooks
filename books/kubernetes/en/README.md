# Introduction

In production, you want to run a container you started with `docker run` on several machines, without stopping it, while you add copies and swap them out. Once you start thinking that way, it becomes hard to manage by hand which container goes on which machine, how to restart one that has failed, and how to switch to a new version.

Kubernetes takes this work over. You write the state you want as a declaration and hand it over, and Kubernetes keeps comparing that state with the current one and closing the difference.

![Used from the bottom up: k3s, Kubernetes, Helm and Kustomize, then Argo CD](images/tools-overview.svg)

This book centers on Kubernetes and covers four tools that you use around it. k3s is a Kubernetes distribution that you can start with one command, and you use it to build a cluster to try things out on your own machine. Kustomize reduces duplication in manifests. Helm packages manifests so that you can distribute them and swap in different values. Argo CD syncs the manifests in a Git repository to the cluster.

## Audience

This book assumes that you have run containers (for example, with Docker) on the Linux command line. For YAML, it is enough to know how indentation and lists work, and Part 2 explains how to write it. Kubernetes is written in Go, but you do not need to know Go to use it.

## Version

The explanations and examples in this book are based on the following versions.

| Tool | Version | Release date |
|---|---|---|
| Kubernetes (k3s) | 1.37.2 (v1.37.2+k3s1) | November 3, 2026 |
| `kubectl` | 1.37.2 | October 28, 2026 |
| Helm | 4.3.2 | November 13, 2026 |
| Argo CD | 3.6.3 | November 24, 2026 |

You can check the versions on your machine with `kubectl version`, `helm version`, and `argocd version`.

## Conventions

Command lines start with `$` to set them apart from their output. The examples use the login name `alice` and the home directory `/home/alice`.

```console
$ kubectl get nodes
NAME    STATUS   ROLES           AGE   VERSION
node1   Ready    control-plane   37s   v1.37.2+k3s1
```

The example cluster is a single-node k3s cluster whose node is `node1` (IP address 192.168.100.11). Chapters that need more than one node say so at the start and add `node2` (192.168.100.12). The suffix at the end of a Pod name, IP addresses, and elapsed times (`AGE`) change on every run, so these values do not match the output on your machine. Examples that do not specify a namespace run in the `default` namespace.

The examples in the Argo CD chapters keep their Git repository on a Gitea server that runs locally, at `http://192.168.100.30:3000/alice/config.git`. Gitea is the only service this book was verified against. Other services, such as GitHub, need authentication settings in addition to the URL.

## Reading this book

Start with [Basic usage](basics/README.md) in Part 1 and [Declaring state with manifests](manifest/README.md) in Part 2. They take you as far as running a Pod, inspecting its state, and declaring it in a manifest. From Part 3 on, you can read whichever chapter you need. Part 3 covers the mechanisms that run applications such as Deployment, Job, and StatefulSet and scheduling, and Part 4 covers networking, configuration, storage, and access control. Part 5 explains how to investigate things that do not run, organized so that you can look them up by symptom.

Part 6 covers Kustomize and Helm, two tools that reduce duplication in manifests. Part 7 covers the layout and operation of k3s, and Part 8 covers GitOps with Argo CD. The recipes in Part 9 combine the pieces from the earlier parts. The appendix has a cheat sheet of `kubectl` commands and a list of environment variables and configuration files.

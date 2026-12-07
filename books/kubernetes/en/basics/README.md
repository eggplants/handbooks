# Basic usage

If you are used to Docker, you may want to start with `docker run -d nginx`. The shortest way to do the same thing in Kubernetes is `kubectl run`, which runs one Pod. But if this Pod disappears, nobody recreates it, and it gets no name that other Pods can use to call it. In real operation, Pods and Deployments run the application, and a Service makes it reachable. To investigate, you use commands such as `kubectl get`.

![Creating a Pod directly and creating it through a Deployment. A Service sits in front of the Pods](../images/basics-flow.svg)

There are two ways to run an application. `kubectl run` creates just one Pod. `kubectl create deployment` creates a Deployment, and the Deployment keeps the specified number of Pods through a ReplicaSet. Of the two, only a Pod created through a Deployment is recreated when it disappears.

You investigate with three commands, `kubectl get`, `kubectl describe`, and `kubectl logs`. They work as they are for any resource that has Pods, whatever its kind.

A Pod gets a new IP address every time it is recreated, so if you call a Pod directly, you can no longer reach it after the next recreation. A Service is an entry point that sits in front of Pods with the same role, and its name and IP address do not change. `kubectl expose` puts a Service in front of a Deployment.

All the examples in this chapter run in the `default` namespace. The [Namespaces](../manifest/namespaces.md) section explains namespaces.

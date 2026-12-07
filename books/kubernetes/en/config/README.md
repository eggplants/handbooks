# ConfigMaps and Secrets

When you run the same container image in development, verification, and production, what changes is the configuration: the database to connect to, the amount of detail in the logs, feature switches. If you write the configuration into the image, you must rebuild the image for each environment. You want to keep configuration outside the image and hand it over when you run the container.

Kubernetes has two resources for holding configuration. A ConfigMap holds configuration that is fine to be seen, such as a log level or a configuration file. A Secret holds values that must not be seen, such as passwords and tokens. You use them in almost the same way.

![A ConfigMap and a Secret are passed to the container as environment variables or files](../images/config-flow.svg)

There are two main ways to use a ConfigMap or Secret from a Pod.

| Method | Content |
|---|---|
| Environment variables | Turns keys and values into the container's environment variables |
| Volume | Mounts them as a directory, with the keys as file names and the values as file contents |

When you want to pass a value to a container's `command` or `args`, put it in an environment variable and refer to it as `$(NAME)`. Environment variables suit an application that reads its configuration from the environment. For an application that reads a configuration file, pass the configuration as a file through a volume. [ConfigMap: keep configuration outside the Pod](configmap.md) explains ConfigMaps, and [Secret: pass secret values](secret.md) explains Secrets.

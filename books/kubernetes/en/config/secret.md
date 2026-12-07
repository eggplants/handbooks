# Secret: pass secret values

You could put a database password or an API token in a ConfigMap and pass it to a Pod. But a ConfigMap is meant to be a place for configuration, and some default roles, such as `view`, can read most resources but not Secrets ([Access control](../rbac/README.md)). Put values like passwords in a Secret. You use it in almost the same way as a ConfigMap.

## Creating a Secret

With `kubectl create secret generic`, you create one by passing keys and values.

```console
$ kubectl create secret generic db-secret --from-literal=username=alice --from-literal=password='S3cret!'
secret/db-secret created
$ kubectl get secret db-secret
NAME        TYPE     DATA   AGE
db-secret   Opaque   2      0s
$ kubectl get secret db-secret -o yaml
apiVersion: v1
data:
  password: UzNjcmV0IQ==
  username: YWxpY2U=
kind: Secret
metadata:
  creationTimestamp: "2026-12-07T01:27:11Z"
  name: db-secret
  namespace: default
  resourceVersion: "6369"
  uid: 14caa1db-bc31-4eff-b1bb-507aba2dd9a0
type: Opaque
```

`Opaque` in `TYPE` is a general-purpose Secret whose contents have no fixed form. The values in `data` are not the original values but values rewritten in base64. **base64 is not encryption.** Anyone can restore the original value immediately.

```console
$ kubectl get secret db-secret -o jsonpath='{.data.password}' | base64 -d
S3cret!
```

The people who can read a Secret's value are those with permission to read Secrets, and the Pods that use that Secret. You set permissions in [Access control](../rbac/README.md). Encryption when the API server stores Secrets is not enabled by default. In k3s, you enable it with the `secrets-encryption` setting.

In a manifest, you write the values in base64 under `data`, or the original values as they are under `stringData`. `stringData` is converted into `data` when it is stored.

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: api-secret
type: Opaque
stringData:
  token: abc123
```

```console
$ kubectl apply -f api-secret.yaml
secret/api-secret created
$ kubectl get secret api-secret -o jsonpath='{.data}'
{"token":"YWJjMTIz"}
```

If you write the original values in a manifest and put that file in Git, the secret values stay in Git too. The values in a Secret manifest can be read as they are, whether in `data` or `stringData`, so do not put Secret manifests in a repository.

## Types of Secrets

A Secret has a `type` that matches its purpose. If you specify a type, Kubernetes checks that the required keys are present.

| `type` | Purpose | Required keys |
|---|---|---|
| `Opaque` | Arbitrary values | None |
| `kubernetes.io/tls` | A TLS certificate and key | `tls.crt`, `tls.key` |
| `kubernetes.io/dockerconfigjson` | Credentials for a container registry | `.dockerconfigjson` |
| `kubernetes.io/basic-auth` | A user name and password | At least one of `username` and `password` |

There are dedicated commands too. You create registry credentials with `kubectl create secret docker-registry`, and if you write the Secret's name in a Pod's `imagePullSecrets`, it is used to pull images. You create a TLS Secret with `kubectl create secret tls NAME --cert=CERTIFICATE --key=KEY`.

```console
$ kubectl create secret docker-registry regcred --docker-server=registry.example.com --docker-username=alice --docker-password='S3cret!'
secret/regcred created
$ kubectl get secret regcred
NAME      TYPE                             DATA   AGE
regcred   kubernetes.io/dockerconfigjson   1      0s
```

## Passing values as environment variables and files

You use a Secret the same way as a ConfigMap. For environment variables, use `secretKeyRef`, and for files, use a `secret` volume.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: secret-pod
spec:
  containers:
    - name: app
      image: busybox:1.37
      args: [sleep, "3600"]
      env:
        - name: DB_PASSWORD
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: password
      volumeMounts:
        - name: creds
          mountPath: /etc/db
          readOnly: true
  volumes:
    - name: creds
      secret:
        secretName: db-secret
```

```console
$ kubectl apply -f secret-pod.yaml
pod/secret-pod created
$ kubectl exec secret-pod -- sh -c 'echo $DB_PASSWORD'
S3cret!
$ kubectl exec secret-pod -- ls /etc/db
password
username
$ kubectl exec secret-pod -- cat /etc/db/username
alice
```

Inside the Pod you see the original values, with the base64 undone. The files are placed on an in-memory file system inside the Pod and are not written to the node's disk.

When you pass a value as an environment variable, it can become visible, for example when you run `env` with `kubectl exec`, in an application's crash dump, or through inheritance by child processes. If you pass it as a file, you can limit who can read it with the file's permissions.

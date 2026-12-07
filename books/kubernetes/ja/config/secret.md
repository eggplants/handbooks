# Secret: 秘密の値を渡す

データベースのパスワードや、API のトークンを、ConfigMap に置いて、Pod に渡してもよい。ただ、ConfigMap は設定の置き場所として使う前提になっていて、`view` のように、Secret だけを読めなくする既定の役割がある（[「アクセス制御」](../rbac/README.md)）。パスワードのような値は Secret に置く。使い方は ConfigMap とほぼ同じである。

## Secret を作る

`kubectl create secret generic` で、キーと値を渡して作る。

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

`TYPE` の `Opaque` は、中身に決まった形がない、一般的な Secret である。`data` の値は元の値ではなく、base64 で書き換えられた値である。**base64 は暗号化ではない。** 元の値は誰でも、すぐに戻せる。

```console
$ kubectl get secret db-secret -o jsonpath='{.data.password}' | base64 -d
S3cret!
```

Secret の値を読めるのは、Secret を読む権限がある人と、その Secret を使う Pod である。権限は[「アクセス制御」](../rbac/README.md)で決める。API サーバーが Secret を保存するときの暗号化は、既定では有効にならない。有効にする方法は k3s では `secrets-encryption` の設定である。

マニフェストでは `data` に base64 で書くか、`stringData` に元の値のまま書く。`stringData` は、保存するときに `data` に変換される。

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

マニフェストに元の値を書くと、そのファイルを Git に置いたとき、秘密の値も Git に残る。Secret のマニフェストは、`data` でも `stringData` でも値がそのまま読み取れるので、リポジトリに置かない。

## Secret の種類

Secret には、用途に合わせた `type` がある。種類を指定すると、必要なキーがそろっているかが検証される。

| `type` | 用途 | 必要なキー |
|---|---|---|
| `Opaque` | 任意の値 | なし |
| `kubernetes.io/tls` | TLS の証明書と鍵 | `tls.crt`、`tls.key` |
| `kubernetes.io/dockerconfigjson` | コンテナレジストリの認証情報 | `.dockerconfigjson` |
| `kubernetes.io/basic-auth` | ユーザー名とパスワード | `username` と `password` の、少なくとも一方 |

専用のコマンドもある。レジストリの認証情報は `kubectl create secret docker-registry` で作り、Pod の `imagePullSecrets` に名前を書くと、イメージの取得に使われる。TLS は `kubectl create secret tls 名前 --cert=証明書 --key=鍵` で作る。

```console
$ kubectl create secret docker-registry regcred --docker-server=registry.example.com --docker-username=alice --docker-password='S3cret!'
secret/regcred created
$ kubectl get secret regcred
NAME      TYPE                             DATA   AGE
regcred   kubernetes.io/dockerconfigjson   1      0s
```

## 環境変数とファイルで渡す

使い方は ConfigMap と同じである。環境変数には `secretKeyRef`、ファイルには `secret` のボリュームを使う。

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

Pod の中では base64 を戻した、元の値が見える。ファイルは Pod の中でメモリ上のファイルシステムに置かれ、ノードのディスクには書かれない。

環境変数で渡すと、`kubectl exec` で `env` を実行したときや、アプリケーションのクラッシュダンプ、子プロセスへの継承などから、値が見えてしまうことがある。ファイルで渡せば、ファイルの権限で、読める範囲を絞れる。

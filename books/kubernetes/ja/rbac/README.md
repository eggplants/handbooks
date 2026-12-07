# アクセス制御

クラスターの API は Pod の作成も、Secret の読み取りも、同じ入口で受け付ける。誰にでも許していれば、誰でもクラスターのすべてを書き換えられる。誰に何を許すかを決めるのが、アクセス制御である。

API サーバーはリクエストを受けると、三つの段階を順に通す。

![リクエストは、認証、認可、アドミッションを通ってから保存される](../images/api-access-flow.svg)

最初の認証は、リクエストを送ったのが誰かを確かめる。クライアント証明書、トークンなどで確かめる。次の認可はその相手に、その操作を許してよいかを調べる。認可の方式の一つが RBAC（ロールベースのアクセス制御）で、k3s では既定で使われる。最後のアドミッションは通ったリクエストの内容を検証したり、書き換えたりする。三つのどこかで断られると、リクエストは保存されない。

## 自分が誰として話しているか

k3s が作る kubeconfig は、`system:admin` というユーザーの、クライアント証明書を持っている。`kubectl auth whoami` で、API サーバーが認識している自分を確かめられる。

```console
$ kubectl auth whoami | head -n 3
ATTRIBUTE                                           VALUE
Username                                            system:admin
Groups                                              [system:masters system:authenticated]
```

`system:masters` グループは、Kubernetes がすべての操作を、RBAC を経由せずに許すグループである。この kubeconfig を持っていれば、クラスターのすべてを操作できる。日常の作業や、アプリケーションには、この権限を渡さず、必要な権限だけを与える。

## RBAC のリソース

RBAC は四つのリソースで、権限を書く。

| リソース | 内容 |
|---|---|
| Role | 1 つの名前空間の中で使える権限（どのリソースに、どの操作を許すか）の一覧 |
| ClusterRole | クラスター全体の権限の一覧。名前空間に属さないリソース（ノードなど）にも使える |
| RoleBinding | Role か ClusterRole を、ユーザー、グループ、ServiceAccount に結び付ける。結び付けの効力は、RoleBinding のある名前空間の中に限られる |
| ClusterRoleBinding | ClusterRole を、クラスター全体で結び付ける |

権限は許す方向にだけ書く。禁止を書く仕組みはなく、書かれていない操作は許されない。

クラスターには、よく使う ClusterRole が最初から入っている。

```console
$ kubectl get clusterrole cluster-admin admin edit view
NAME            CREATED AT
cluster-admin   2026-12-07T01:06:17Z
admin           2026-12-07T01:06:17Z
edit            2026-12-07T01:06:17Z
view            2026-12-07T01:06:17Z
```

| ClusterRole | 許す操作 |
|---|---|
| `cluster-admin` | すべて |
| `admin` | 名前空間の中のほぼすべて。Role と RoleBinding も作れる |
| `edit` | 名前空間の中の、ほとんどのリソースの読み書き。Role と RoleBinding は作れない |
| `view` | 名前空間の中の、ほとんどのリソースの読み取り。Secret は読めない |

権限を与える相手は人間のユーザーと、Pod の中で動くアプリケーションである。後者の権限は ServiceAccount で与える。[「ServiceAccount と Role: Pod に権限を与える」](serviceaccount.md)で説明する。

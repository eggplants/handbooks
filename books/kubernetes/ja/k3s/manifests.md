# マニフェストの自動適用と HelmChart

クラスターを作るたびに、同じアプリケーションを入れる手順を、手で実行したくない。k3s の server は決まったディレクトリのマニフェストを、起動時と、ファイルが変わったときに、自動で適用する。この仕組みが、k3s が最初から入れている部品を入れる手段にもなっている。

## `/var/lib/rancher/k3s/server/manifests`

server のノードの `/var/lib/rancher/k3s/server/manifests` に置いたファイルは、`kubectl apply` と同じように、クラスターに適用される。最初から、k3s の部品のマニフェストが入っている。

```console
$ sudo ls /var/lib/rancher/k3s/server/manifests
ccm.yaml
coredns.yaml
gateway-api-crd.yaml
local-storage.yaml
metrics-server
rolebindings.yaml
runtimes.yaml
traefik.yaml
```

`coredns.yaml`、`traefik.yaml`、`local-storage.yaml`、`metrics-server` は、k3s が入れる部品のマニフェストである。ほかのファイルも含めて、k3s が起動するたびに書き直すので、手で変えない。変えたい部品が Helm のチャートで入るもの（Traefik など）なら、あとで説明する `HelmChartConfig` を使う。それ以外の部品は `--disable` で止めて、自分のマニフェストで置き換える。

自分のマニフェストもここに置ける。1 つのファイルには `---` で区切って、複数のリソースを書ける。ファイルの名前は `AddOn` というリソースの名前になるので、小文字の英数字とハイフンだけにする。

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: auto
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: greeting
  namespace: auto
data:
  message: hello from the manifests directory
```

```console
$ sudo tee /var/lib/rancher/k3s/server/manifests/greeting.yaml < greeting.yaml > /dev/null
$ kubectl get configmap greeting --namespace auto
NAME       DATA   AGE
greeting   1      2s
$ kubectl get addons --namespace kube-system -o name | grep -E 'greeting|coredns|traefik'
addon.k3s.cattle.io/coredns
addon.k3s.cattle.io/greeting
addon.k3s.cattle.io/traefik
```

ファイルを置くだけで、ConfigMap ができた。ファイルを置いてから適用されるまで、数秒から数十秒かかることがある。ディレクトリのファイルは `kube-system` 名前空間の `AddOn` として追跡される。適用のエラーは `kubectl describe addon` や、`kube-system` のイベントに出る。

ファイルを消しても、`AddOn` と、作られたリソースは消えない。リソースを消すには、`kubectl delete` を使う。

```console
$ sudo rm /var/lib/rancher/k3s/server/manifests/greeting.yaml
$ kubectl get addons --namespace kube-system -o name | grep greeting
addon.k3s.cattle.io/greeting
$ kubectl get configmap greeting --namespace auto
NAME       DATA   AGE
greeting   1      12s
$ kubectl delete namespace auto
namespace "auto" deleted
```

k3s が入れる部品を入れたくないときは、`--disable` で止める。たとえば、Traefik を使わないクラスターは、`--disable=traefik` で作る。マニフェストのファイルに `.skip` の拡張子を足した、空のファイル（`traefik.yaml.skip`）を置く方法もある。

## HelmChart: Helm のチャートを自動で入れる

k3s には、Helm Controller が入っていて、`HelmChart` というリソースで、Helm のチャートを入れられる。`helm install` のオプションが `HelmChart` のフィールドとして書ける。マニフェストのディレクトリに置けば、クラスターを作るたびに、チャートが入る。

| フィールド | `helm` のオプション |
|---|---|
| `spec.chart` | チャートの名前 |
| `spec.repo` | チャートのリポジトリの URL（`--repo`） |
| `spec.version` | チャートのバージョン（`--version`） |
| `spec.targetNamespace` | 入れる名前空間（`--namespace`） |
| `spec.createNamespace` | 名前空間を作る（`--create-namespace`） |
| `spec.set` | 値を上書きする（`--set`） |
| `spec.valuesContent` | 値を YAML で書く（`--values`） |

`podinfo` のチャートを、`HelmChart` で入れる。

```yaml
apiVersion: helm.cattle.io/v1
kind: HelmChart
metadata:
  name: podinfo
  namespace: kube-system
spec:
  repo: https://stefanprodan.github.io/podinfo
  chart: podinfo
  version: 6.17.0
  targetNamespace: demo
  createNamespace: true
  set:
    replicaCount: "2"
```

```console
$ kubectl apply -f podinfo-chart.yaml
helmchart.helm.cattle.io/podinfo created
$ kubectl get helmchart podinfo --namespace kube-system
NAME      REPO                                     CHART     VERSION   TARGETNAMESPACE   BOOTSTRAP   FAILED
podinfo   https://stefanprodan.github.io/podinfo   podinfo   6.17.0    demo                          False
$ kubectl get jobs --namespace kube-system | grep helm-install-podinfo
helm-install-podinfo           Complete   1/1           3s         3s
$ kubectl get deployments --namespace demo
NAME      READY   UP-TO-DATE   AVAILABLE   AGE
podinfo   2/2     2            2           2s
```

Helm Controller は `helm-install-podinfo` という Job を作り、その Pod が `helm` を実行して、チャートを入れる。入ったものは `helm` コマンドで見ても、ふつうのリリースである。

```console
$ helm list --namespace demo
NAME   	NAMESPACE	REVISION	UPDATED                                	STATUS  	CHART         	APP VERSION
podinfo	demo     	1       	2026-12-07 01:36:38.331209179 +0000 UTC	deployed	podinfo-6.17.0	6.17.0
```

`HelmChart` を消すと、Helm Controller が、リリースをアンインストールする。

```console
$ kubectl delete helmchart podinfo --namespace kube-system
helmchart.helm.cattle.io "podinfo" deleted from kube-system namespace
$ helm list --namespace demo
NAME	NAMESPACE	REVISION	UPDATED	STATUS	CHART	APP VERSION
```

## HelmChartConfig: 同梱の部品の設定を変える

Traefik のように、k3s が入れるチャートの値を変えたいときは、マニフェストのファイルを書き換えずに、`HelmChartConfig` に値を書く。名前と名前空間が、対象の `HelmChart` と同じものを作ると、その `valuesContent` が、既定の値に重ねられる。

```yaml
apiVersion: helm.cattle.io/v1
kind: HelmChartConfig
metadata:
  name: traefik
  namespace: kube-system
spec:
  valuesContent: |-
    logs:
      general:
        level: DEBUG
```

これを、`/var/lib/rancher/k3s/server/manifests` に置くと、Traefik のチャートが、この値で入れ直される。この例は書き方を示すもので、実行はしていない。値の優先順位はチャートの既定、`HelmChart` の `valuesContent`、`HelmChartConfig` の `valuesContent`、`HelmChart` の `spec.set` の順に、あとのものが優先される。

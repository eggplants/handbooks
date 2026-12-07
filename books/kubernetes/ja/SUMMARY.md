# Summary

* [はじめに](README.md)

## 第 1 部 イントロダクション

* [Kubernetes とはなにか](intro/README.md)
  * [クラスターの構成要素](intro/components.md)
  * [動作環境](intro/requirements.md)
  * [`kubectl` の導入](intro/kubectl.md)
  * [k3s でクラスターを立てる](intro/k3s.md)
* [基本的な使い方](basics/README.md)
  * [`kubectl run`: Pod を動かす](basics/pod.md)
  * [`kubectl get` / `kubectl describe` / `kubectl logs`: 状態を調べる](basics/inspect.md)
  * [`kubectl create deployment` / `kubectl scale`: Pod の数を保つ](basics/deployment.md)
  * [`kubectl expose`: Service で到達先を固定する](basics/service.md)

## 第 2 部 マニフェストと `kubectl`

* [マニフェストで状態を宣言する](manifest/README.md)
  * [`kubectl apply` / `kubectl diff`: 宣言した状態を反映する](manifest/apply.md)
  * [`kubectl explain` / `kubectl api-resources`: 書き方を調べる](manifest/explain.md)
  * [ラベルとセレクター](manifest/labels.md)
  * [名前空間](manifest/namespaces.md)
  * [`-o` / `-l` / `--sort-by`: 出力を整える](manifest/output.md)
  * [`kubectl config`: kubeconfig とコンテキスト](manifest/kubeconfig.md)

## 第 3 部 アプリケーションを動かす

* [Pod、ReplicaSet、Deployment](workloads/README.md)
  * [`kubectl rollout`: ローリングアップデートとロールバック](workloads/rollout.md)
  * [`startupProbe` / `readinessProbe` / `livenessProbe`: 起動と準備の完了を伝える](workloads/probes.md)
  * [`resources`: CPU とメモリを割り当てる](workloads/resources.md)
  * [Job / CronJob: 終わる処理を動かす](workloads/jobs.md)
  * [DaemonSet: 全ノードで動かす](workloads/daemonset.md)
  * [StatefulSet: 名前とストレージを保つ](workloads/statefulset.md)
* [スケジューリングとスケーリング](scheduling/README.md)
  * [`nodeSelector` / `affinity` / `tolerations`: Pod を置くノードを決める](scheduling/placement.md)
  * [`kubectl cordon` / `kubectl drain`: ノードを保守する](scheduling/drain.md)
  * [`kubectl autoscale`: 負荷に応じて Pod を増やす](scheduling/autoscale.md)

## 第 4 部 ネットワーク、設定、ストレージ

* [Service とネットワーク](network/README.md)
  * [Service の DNS 名](network/dns.md)
  * [NodePort と LoadBalancer](network/exposure.md)
  * [Ingress: HTTP で外に公開する](network/ingress.md)
  * [NetworkPolicy: Pod 同士の通信を絞る](network/policy.md)
* [ConfigMap と Secret](config/README.md)
  * [ConfigMap: 設定を Pod の外に置く](config/configmap.md)
  * [Secret: 秘密の値を渡す](config/secret.md)
* [ストレージ](storage/README.md)
  * [PersistentVolumeClaim: 消えないストレージを使う](storage/pvc.md)
* [アクセス制御](rbac/README.md)
  * [ServiceAccount と Role: Pod に権限を与える](rbac/serviceaccount.md)
  * [`kubectl auth can-i`: 権限を確かめる](rbac/can-i.md)

## 第 5 部 トラブルシュート

* [調べる道具](debug/README.md)
  * [`kubectl exec` / `kubectl port-forward`: 動いている Pod に入る](debug/exec.md)
  * [`kubectl debug`: 調べるためのコンテナを追加する](debug/debug.md)
* [症状から探す](symptoms/README.md)
  * [Pending のまま動かない](symptoms/pending.md)
  * [`ImagePullBackOff` と `CrashLoopBackOff`](symptoms/backoff.md)
  * [Service に届かない](symptoms/unreachable.md)

## 第 6 部 マニフェストを管理する

* [Kustomize: ベースとオーバーレイ](kustomize/README.md)
* [Helm とはなにか](helm/README.md)
  * [Helm の導入](helm/install.md)
  * [`helm install` / `helm upgrade` / `helm rollback`: リリースを管理する](helm/release.md)
  * [`helm create` / `helm template`: チャートを書く](helm/chart.md)
  * [`helm repo` / `helm push`: チャートを配る](helm/repo.md)

## 第 7 部 k3s

* [k3s の構成](k3s/README.md)
  * [`config.yaml`: 起動オプションを設定ファイルに置く](k3s/config.md)
  * [マニフェストの自動適用と HelmChart](k3s/manifests.md)
  * [ノードの追加、バックアップ、アップグレード](k3s/operations.md)

## 第 8 部 Argo CD

* [GitOps と Argo CD](argocd/README.md)
  * [Argo CD の導入](argocd/install.md)
  * [Application: Git のマニフェストを同期する](argocd/application.md)
  * [`automated` / `prune` / `selfHeal`: 自動で同期する](argocd/sync-policy.md)
  * [Helm と Kustomize と App of Apps と ApplicationSet](argocd/tools.md)

## 第 9 部 レシピ

* [`kubectl` と `jq` で一覧を加工する](recipes/jq.md)
* [Web アプリを公開する](recipes/web-app.md)
* [Git の変更を Argo CD で反映する](recipes/gitops.md)

## 付録

* [`kubectl` コマンド早見表](appendix/kubectl.md)
* [環境変数と設定ファイル](appendix/env.md)

# GitOps と Argo CD

`kubectl apply` を手で実行する運用では、誰が、いつ、何を反映したのかが、実行した人の記憶にしか残らない。クラスターの今の状態がリポジトリのどのバージョンのマニフェストなのかも分からなくなる。誰かが `kubectl edit` で直接変えれば、リポジトリとクラスターは、気づかないうちに食い違う。

GitOps は望ましい状態を Git のリポジトリに置き、Git を唯一の正とする運用である。変更は Git へのコミットで行う。履歴が残り、取り込む前にレビューでき、問題があれば `git revert` で戻せる。クラスターを Git に一致させる仕事は、クラスターの中で動く仕組みが担う。

Argo CD はその仕組みを提供する、Kubernetes 用の宣言的な GitOps のデリバリーツールである。<https://github.com/argoproj/argo-cd> で開発されていて、Go で書かれ、ライセンスは Apache License 2.0 である。

![Argo CD は、Git のマニフェストと、クラスターの今の状態を見比べて、差を同期する](../images/gitops-flow.svg)

Argo CD はクラスターの中で動いて、Git のリポジトリを、定期的に取得する。取得したマニフェストと、クラスターに実際にあるリソースを見比べて、差があれば、それを知らせる。同期を命じられる（あるいは、自動の同期が設定されている）と、差を埋めて、Git のとおりにする。外から `kubectl apply` する方式と違い、クラスターの認証情報を、CI のような外部のシステムに渡さなくてよい。CI はマニフェストをコミットするだけである。

## Argo CD の言葉

Argo CD の使い方は Application というリソースを作ることに、ほとんど集約される。

| 言葉 | 意味 |
|---|---|
| Application | 「Git のどこにあるマニフェストを、どのクラスターの、どの名前空間に入れるか」を書いた、Argo CD のリソース |
| Sync | Git のマニフェストを、クラスターに反映すること |
| Sync Status | Git とクラスターが一致しているか。一致していれば `Synced`、食い違っていれば `OutOfSync` |
| Health Status | クラスターに入れたリソースが、動いているか。`Healthy`、`Progressing`、`Degraded`、`Missing` など |
| Project | Application をまとめる単位。入れてよい Git のリポジトリや、入れ先を制限できる。最初から `default` がある |

Sync Status は Git とクラスターの差を、Health Status はリソースの動作の状態を表す。Git のとおりに反映されていて（`Synced`）も、イメージを取得できない Pod があれば、`Healthy` にはならない。反映の直後は `Progressing` と表示され、そのまま進まなければ `Degraded` になる。

この章の実行例は Argo CD 3.6.3 を、`default` のプロジェクトで使う。マニフェストを置く Git のリポジトリは、手元で動かす Gitea の `http://192.168.100.30:3000/alice/config.git` である。GitHub などの、ほかの Git のサービスでも、公開されているリポジトリなら、URL を変えるだけで同じように使える。非公開のリポジトリは、Argo CD にリポジトリの認証情報を登録する手順が、別に要る。

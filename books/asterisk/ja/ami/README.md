# コールファイルと AMI

外のプログラムから、Asterisk に電話をかけさせたい。通話の様子を、リアルタイムで知りたい。Asterisk は外から PBX を操作する窓口を、いくつか持っている。この章ではいちばん手軽な、コールファイルと、AMI（Asterisk Manager Interface）を扱う。

![外のプログラムが、AMI、AGI、ARI、コールファイルで Asterisk と通信する図](../images/interfaces-overview.svg)

| 窓口 | 向き | 使いどころ |
|---|---|---|
| コールファイル | 外のプログラム → Asterisk | ファイルを一つ置くだけで、発信を依頼する |
| AMI | 双方向（TCP） | 操作の命令（Action）を送り、通話の出来事（Event）を受け取る。監視、発信、状態の取得 |
| AGI | Asterisk → 外のプログラム | ダイヤルプランの途中で、外のプログラムに、通話の制御を任せる（[「AGI」](../agi/README.md)） |
| ARI | 双方向（HTTP と WebSocket） | 外のアプリケーションが、通話を丸ごと制御する（[「ARI」](../ari/README.md)） |

Asterisk の `LICENSE` には AMI、AGI、ARI を使って Asterisk を管理、制御する外のアプリケーションは、GPL やそれと互換のライセンスにしなくてよい、というプロジェクトの見解が書かれている（[「Asterisk とはなにか」](../intro/what-is-asterisk.md)）。

**どの窓口も PBX を、外から操作できる。** 認証と、接続元の制限をかけずに公開すると、見知らぬ人に、外線へ発信させられたり、通話を盗み聞きされたりする（[「セキュリティ」](../security/README.md)）。

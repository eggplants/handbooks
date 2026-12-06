# 合成

`cdktn synth` は、Terraform も OpenTofu も呼ばず、`cdktf.json` の `app` に書かれたコマンドを実行する。アプリケーションが最後に `app.synth()` を呼ぶと、`App` が自分に属するスタックを順に Terraform の設定に変換して、`cdktf.out/` に書き出す。`cdktn` はそのあと、書き出された `manifest.json` を読んで、どのスタックができたかを表示する。

![`cdktf.out/` には、全体の目録の `manifest.json` と、スタックごとのディレクトリができる](../images/cdktf-out.svg)

`cdktf.out/` の中は全体の目録とスタックごとのディレクトリに分かれる。`manifest.json` は、スタックの名前、置き場所、依存するスタックを記録する。スタックごとのディレクトリ `stacks/<名前>/` が Terraform や OpenTofu を実行するときの作業ディレクトリになり、`cdk.tf.json` と `settings.tf.json`、`settings.tofu.json` が入る。`cdktn diff` や `cdktn deploy` が動くと、この作業ディレクトリに `.terraform/`、`.terraform.lock.hcl`、`plan` も加わる。リソースが作るファイルも、`local_file` のようにここに置かれることがある。

合成は Terraform や OpenTofu を呼ばない。プロバイダーのバインディングがそろっていれば、クラウドの認証もネットワークも要らず、出力を見るだけで設定が意図どおりかを確かめられる。

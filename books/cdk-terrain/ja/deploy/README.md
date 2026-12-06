# 反映

`cdktn diff`、`cdktn deploy`、`cdktn destroy` は、どれも同じ手順で動く。まず `cdktn synth` と同じ合成を行い（`--skip-synth` を付ければ省ける）、続けて、合成したスタックごとに `cdktf.out/stacks/<名前>/` で Terraform や OpenTofu を呼ぶ。`init` でプロバイダーを用意し、`diff` なら `plan` を、`deploy` なら承認を待ってから `apply` を、`destroy` なら `destroy` を実行する。

![`deploy` は依存される側のスタックから、`destroy` は依存する側のスタックから進む](../images/stack-order.svg)

スタックの間に依存があると、実行する順番が決まる。`deploy` は、依存される側（図の `base`）を先に、依存する側（`app`）をあとに反映する。`destroy` は逆で、`app` を先に片づけてから `base` を片づける。依存は `manifest.json` の `dependencies` に記録されていて、`cdktn` はスタックの間の出力や参照から自動で見つける。

スタックが複数あるアプリケーションでは、コマンドの引数に対象のスタックの名前を渡す。`*` を渡すと、すべてのスタックが対象になる。スタックが一つだけのときは、名前を省略できる。

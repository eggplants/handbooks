# イントロダクション

Terraform の設定で、同じ形のブロックが増えていくときは、HCL の `for_each` や `dynamic` ブロックで寄せられる。ただし、条件が重なると式は読みにくくなる。

CDK Terrain（`cdktn`）はこの繰り返しや条件を、ふだん使っているプログラミング言語に任せる。TypeScript で書いたアプリケーションを実行すると、Terraform が読める JSON が出力される。実際にインフラを変えるのは、これまでどおり Terraform か OpenTofu である。

![コードが `cdktn synth` で Terraform の JSON になり、Terraform か OpenTofu が反映する流れ](../images/pipeline.svg)

図のとおり、`cdktn` の仕事は二つの段階に分かれる。`main.ts` を実行して `cdktf.out/` に JSON を書き出す段階を合成（synth）と呼び、これが `cdktn synth` である。そのあとの `init`、`plan`、`apply` は、`cdktn` が Terraform か OpenTofu を呼び出して実行する。`cdktn diff` と `cdktn deploy` と `cdktn destroy` はどれも先に合成を行い、続けて Terraform や OpenTofu のコマンドを呼ぶ。`--skip-synth` を付けると、合成を省いて、`cdktf.out/` にある設定をそのまま使う。

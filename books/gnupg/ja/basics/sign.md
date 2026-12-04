# `--detach-sign` / `--verify`: 署名して改ざんを見つける

アリスは、ボブに送った見積書が途中で書き換えられていないことを、ボブが確かめられるようにしたい。署名を付ければ、内容が 1 文字でも変わると検証に失敗する。

署名の形はいくつかあり、まず試すなら `--detach-sign`（`-b`）が分かりやすい。ファイルは変えずに、署名だけを別のファイルに作る。

```console
$ printf '見積金額は 120 万円です\n' > estimate.txt
$ gpg --detach-sign estimate.txt
$ ls -l estimate.txt*
-rw-rw-rw- 1 alice alice  33 Dec  4 12:46 estimate.txt
-rw-rw-rw- 1 alice alice 147 Dec  4 12:46 estimate.txt.sig
```

`estimate.txt.sig` が署名である。ボブには見積書と署名の二つを送る。ボブは `--verify` に署名ファイルと対象のファイルを並べて渡す。

```console
$ export GNUPGHOME=$HOME/bobhome
$ gpg --verify estimate.txt.sig estimate.txt
gpg: Signature made Fri Dec  4 12:46:59 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Good signature from "alice <alice@example.com>" [full]
```

`Good signature` が出れば、アリスの秘密鍵で署名されていて、内容が署名したときから変わっていない。末尾の `[full]` は、この鍵がアリス本人のものだと、ボブの環境でどの程度見なされているかを表す有効性である。

途中で金額が書き換えられると、検証は失敗する。

```console
$ printf '見積金額は 12 万円です\n' > estimate.txt
$ gpg --verify estimate.txt.sig estimate.txt; echo "終了コード: $?"
gpg: Signature made Fri Dec  4 12:46:59 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: BAD signature from "alice <alice@example.com>" [full]
終了コード: 1
```

`BAD signature` と終了コード 1 が返る。スクリプトから使うときは、出力の文言ではなく、終了コードで成否を判定する。

署名には本文に署名を埋め込む `--sign` と、読める文章のまま署名を付ける `--clearsign` もある。違いは[「`--sign` / `--clearsign` / `--detach-sign`: 署名の形を選ぶ」](../sign/sign.md)で説明する。

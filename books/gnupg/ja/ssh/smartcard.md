# スマートカードに鍵を置く

秘密鍵をファイルとして持ち歩く代わりに、OpenPGP 対応のスマートカード（YubiKey や Nitrokey など）に置く方法がある。カードに入れた秘密鍵は取り出せないので、ファイルとして複製されることがない。カードに署名や復号を頼むのは `scdaemon` で、`gpg-agent` を通じて `gpg` から使われる。

```console
$ gpg --card-status
$ gpg --edit-card
```

`gpg --card-status` は、挿したカードの情報（製造元、シリアル番号、鍵のフィンガープリント）を出す。`--edit-card` は、カードの設定を変える対話の操作である。PIN の変更や、鍵の生成を、ここで行う。カード専用のコマンド `gpg-card` もある。

カードへ鍵を移すには、鍵の編集画面で、副鍵を選んで `keytocard` を実行する。

```console
$ gpg --edit-key alice@example.com
gpg> key 1
gpg> keytocard
gpg> save
```

`keytocard` で秘密鍵をカードに移し、`save` で保存すると、鍵束の秘密鍵は、カードにあることを示すスタブに置き換わる。**カードに移した鍵はカードの外に取り出せない。** 移す前に、秘密鍵のバックアップを取っておく。

カードの鍵は通常の鍵と同じように、`gpg --sign` や `gpg --decrypt` で使える。操作のたびに、カードの PIN を尋ねられる。

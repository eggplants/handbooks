# フィンガープリントで鍵を確かめる

メールで届いた公開鍵が本当にボブのものだと、どうやって確かめるか。メールの差出人は偽れるし、鍵を載せた Web ページも書き換えられる。そこで、鍵そのものの指紋にあたる、フィンガープリントを使う。

フィンガープリントは鍵の内容から計算した 40 桁の 16 進数で、鍵が一文字でも違えば別の値になる。`--fingerprint` で表示する。

```console
$ gpg --fingerprint bob
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774 F30D 5E03 358C 58E3  EB6D 25FF 3E7E 3D09 54E6
uid           [ unknown] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      0053 5C4E 7241 D3B6 CD24  363A 4358 F372 415F EC25
```

4 桁ずつの区切りは読み上げや目視での照合を楽にするためのものである。手元の値と、ボブから**別の経路**で受け取った値を照合する。会って読み上げてもらう、電話で聞く、名刺や署名入りの別のメールに書いてあるものと比べる、といった方法がある。

メールで受け取った公開鍵と、同じメールに書かれたフィンガープリントを比べても意味がない。メールを書き換えられる人は、両方を書き換えるからである。

## ファイルの鍵を、取り込まずに確かめる

取り込む前に、ファイルの鍵のフィンガープリントを見るには、`--show-keys` に `--fingerprint` を足す。

```console
$ GNUPGHOME=$HOME/bobhome gpg --armor --export bob@example.com > bob.pub.asc
$ gpg --show-keys --fingerprint bob.pub.asc
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774 F30D 5E03 358C 58E3  EB6D 25FF 3E7E 3D09 54E6
uid                      bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      0053 5C4E 7241 D3B6 CD24  363A 4358 F372 415F EC25
```

フィンガープリントは鍵束に取り込み済みの鍵でも、ファイルの鍵でも、同じ値になる。

## キー ID の短縮形は照合に使わない

16 進数の末尾 8 桁や 16 桁だけを使う、キー ID での照合は避ける。短い ID は同じ値の別の鍵を作れてしまう。照合には 40 桁すべてを使う。

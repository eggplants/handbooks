# Asterisk の導入

`apt install asterisk` で入るなら、それが一番早い。ところが Debian 13 には `asterisk` のパッケージがなく、Ubuntu 24.04 と Fedora 44 にあるのは 20.6.0 と 18.26.4 だった。24 系の LTS を使うなら、ソースからビルドするしかない。

ビルドは手間がかかりそうに見えて、手順はほぼ決まっている。前提のパッケージを入れ、`./configure` と `make menuselect` で何をビルドするかを決め、`make` と `make install` で置く。サンプルの設定ファイルを置き、`asterisk` ユーザーの権限で起動すれば、CLI から動作を確かめられる。

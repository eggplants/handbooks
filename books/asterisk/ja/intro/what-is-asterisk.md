# Asterisk とはなにか

Asterisk は電話交換機（PBX）の機能をソフトウェアで実現するオープンソースのテレフォニー基盤である。開発は [asterisk/asterisk](https://github.com/asterisk/asterisk) で行われ、実装言語は C、ライセンスは GNU General Public License version 2 である。

## 来歴

Asterisk は 1999 年に Mark Spencer が作りはじめた。Mark Spencer は当時、Linux のサポート事業（Linux Support Services）を営んでおり、社内で使う電話交換機が高価だったために、自分で書くことにしたという。Linux Support Services は 2001 年に Digium と名前を変えた。2018 年からは Sangoma Technologies が Asterisk を開発している。著作権表示も Sangoma になっている（出典: 公式ドキュメントの歴史のページと、ソースの `README.md`）。

## ライセンス

ソースに同梱の `LICENSE` は GPL version 2 に加えて、次の三点を定めている。

- GPL を望まない組織には、Sangoma と個別に交渉して別のライセンスを得る道がある。
- AMI、AGI、ARI という三つの管理用プロトコルで Asterisk を外から操作するアプリケーションは、GPL に従わなくてよいと Sangoma は考えている。仮に裁判所が反対の判断を下しても、どんなライセンスで公開するアプリケーションにもこれらのプロトコルを使ってよい、という許諾が明記されている。
- 「Asterisk」の名前とロゴは Sangoma US Inc の商標であり、ソースコードの単純な再配布を超える用途には、商標のポリシーに従う必要がある。

三つのプロトコルの扱いは、「外部のプログラムから PBX を操作する」使い方を考えるうえで重要になる。本書の第 4 部で使い方を述べる。

## 何ができるか

電話機を内線として登録させ、内線どうしと外線との通話をつなぐのが最も基本の仕事である。そのうえに、次のような機能がモジュールとして載っている。

- 留守番電話（ボイスメール）、会議室、通話の保留とパーキング、一斉放送（ページング）
- 着信を複数の担当者へ順に割り振るキュー
- 音声ガイダンスで分岐する自動応答（IVR）
- 通話記録（CDR）やデータベースとの連携
- 外部のプログラムから PBX を操作するインターフェース（AMI、AGI、ARI）
- ブラウザを電話機にする WebRTC への対応

Asterisk はこれらを組み合わせるための部品を提供する。どう組み合わせるかはダイヤルプランという設定で書く。PBX として使うために必要な設定は、電話機をつなぐ設定、ダイヤルプラン、必要な機能の設定の三つである。本書はこの順に説明する。

## 製品としての Asterisk

Asterisk をもとにした PBX 製品は多い。FreePBX や Issabel のように、Asterisk に管理用の Web 画面を被せた製品である。設定を画面から行えるので、導入は早い。一方で、製品の画面が提供しない設定には手が届きにくい。本書は Asterisk 本体を直接設定する方法を述べる。製品の画面を使う場合でも、その裏で動いているのはここで述べる設定ファイルとコマンドである。

## 動かして確かめる

導入に入る前に、手元の Asterisk が何者かを尋ねる最も短い方法を見ておく。

```console
$ asterisk -V
Asterisk 24.0.0
$ asterisk -rx 'core show version'
Asterisk 24.0.0 built by root @ buildkitsandbox on a x86_64 running Linux on 2026-12-06 23:23:09 UTC
```

`asterisk -V` は、実行ファイルのバージョンを表示して終わる。`asterisk -rx '<コマンド>'` は、動作中の Asterisk に接続して、コマンドを一つ実行する。本書の実行例はこのかたちで Asterisk の CLI を呼ぶ。CLI の詳しい使い方は[「起動と動作の確認」](../install/start.md)で述べる。

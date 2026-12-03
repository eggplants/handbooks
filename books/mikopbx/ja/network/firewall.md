# ファイアウォール: サブネットごとに通信を許可する

新しい MikoPBX のファイアウォールには、ルールが一つだけ入っている。「Internet」という名前で、すべての接続元（`0.0.0.0/0`）に、すべてのサービスを許可するルールである。このままでは何も制限されていない。運用を始める前に、社内のネットワークには広く、それ以外には必要なものだけを許可する形に直す。

## ルールの見方

メニューの「ファイアウォール」を開くと、サブネットごとの行と、サービスごとの列でできた表が出る。

![ファイアウォールの画面。行がサブネット、列がサービスで、許可は緑のチェック、拒否は赤の × で表示される](../images/screen-firewall-list.png)

| 列 | 対象 | 既定のポート |
|---|---|---|
| SIP & RTP | 電話機とプロバイダーの接続、音声 | 5060、5061、10000〜10800 |
| IAX | IAX2 でのプロバイダーの接続 | 4569 |
| WEB | 管理画面と REST API | 80、443 |
| SSH | コンソールへの接続 | 22 |
| AMI | Asterisk Manager Interface | 5038 |
| AJAM,WebRTC,ARI | Asterisk の HTTP のインターフェース | 8088、8089 |
| ICMP | ping への応答 | |

接続があると、MikoPBX は接続元のアドレスを含むサブネットのルールを探し、その行の設定に従う。どのルールにも当てはまらない接続元には、「Internet」の行が使われる。

いちばん上のスイッチ「ファイアウォールとハッキング対策が有効」をオフにすると、ファイアウォールとハッキング保護の両方が止まる。原因を切り分けるための一時的な操作にとどめる。

## サブネットを足す

「新しいサブネットを追加」を押し、サブネットと、そこに許可するサービスを決める。

![ファイアウォールのルールのフォーム。サービスごとのスイッチで許可と拒否を切り替える](../images/screen-firewall-form.png)

「追加オプション」には二つのスイッチがある。

| スイッチ | 意味 |
|---|---|
| これは VPN またはローカルエリアネットワークであり… | このサブネットを内側のネットワークとして扱う。ここにある電話機には、NAT の外側のアドレスではなく内側のアドレスを伝える |
| このネットワークからのアドレスを決してブロックしないでください… | このサブネットからの認証の失敗を、ハッキング保護の対象から外す |

二つめのスイッチは社内のネットワークのルールでオンにしておくとよい。電話機の設定を間違えたまま再起動を繰り返しても、社内のアドレスがブロックされなくなる。

## 最小の構成

小さな事務所なら、次の二行から始められる。

| サブネット | 許可するもの |
|---|---|
| 社内のネットワーク（例: `192.168.1.0/24`） | すべて |
| Internet（`0.0.0.0/0`） | SIP & RTP だけ。社外に電話機もプロバイダーもないなら、これも拒否する |

プロバイダーのサーバーのアドレスが分かっているなら、そのアドレスだけのルールを作って SIP & RTP を許可し、「Internet」の行ではすべて拒否する形が、もっとも狭い。

**「Internet」の行で WEB を拒否する前に、自分の接続元が別のルールで許可されていることを確かめる。** 確かめずに保存すると、管理画面に入れなくなる。

## 効いていることを確かめる

例として、一台の電話機のアドレス（`172.17.0.3`）だけのルールを作り、SIP & RTP を拒否した。保存すると、Asterisk が読む拒否のリストにアドレスが入る。

```console
$ docker exec mikopbx grep deny /etc/asterisk/network_filters_deny_acl.conf
; NetworkFilters deny rules - DO NOT EDIT MANUALLY
deny=172.17.0.3/32
```

その電話機が登録しようとすると、Asterisk のログに拒否の記録が残る。

```console
$ docker exec mikopbx grep 'ACL' /storage/usbdisk1/mikopbx/log/asterisk/messages | tail -2
[2026-12-03 22:17:06] NOTICE[166779] acl.c: SIP ACL: Rejecting '172.17.0.3' due to a failure to pass ACL 'acl_fail2ban'
[2026-12-03 22:17:06] WARNING[166779] res_pjsip_acl.c: Incoming SIP message from 172.17.0.3:54024 did not pass ACL test
```

すでに登録していた電話機は、登録の有効期限が切れるまで一覧に残る。拒否が効くのは次に登録を更新しようとしたときからである。

## Docker で動かしているときの違い

実機や仮想マシンに入れた MikoPBX は、ファイアウォールを Linux の iptables で実現する。Docker のコンテナの中では、MikoPBX は iptables を操作しない。代わりに、Asterisk と Nginx に拒否のリストを渡して、それぞれに接続を断らせる。上の実行例はこの方式で動いている。

この違いから、Docker には次の制約がある。

- 制御できるのは SIP & RTP、IAX、WEB、AMI の四つである。フォームでは SSH、AJAM,WebRTC,ARI、ICMP のスイッチが操作できない表示になる。これらのポートを閉じるには、ホストのファイアウォールを使うか、ポートを公開しない。
- ブリッジネットワークでは管理画面への接続元がすべて Docker のゲートウェイに見えるので、WEB の制限とハッキング保護が管理画面に対して働かない（[「ネットワークとファイアウォール」](README.md)）。

警告の中の「自分のIPの可視性を確認」を押すと、MikoPBX に自分の接続元がどう見えているかを調べられる。同じことは API でもできる。

```console
$ curl -s -H "Authorization: Bearer $API_KEY" \
    http://127.0.0.1:8080/pbxcore/api/v3/system:checkClientIpVisibility | jq -c .data
{"remote_addr":"172.17.0.1","x_forwarded_for":null,"x_real_ip":null,"container_mode":"bridge","is_docker":true,"verdict":"ip_not_visible"}
```

`verdict` が `ip_not_visible` なら、接続元は見えていない。`remote_addr` が Docker のゲートウェイになっている。

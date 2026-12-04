# `tailscale ping`: 通信の経路を確かめる

つながらないとき、原因が経路にあるのか、相手のサービスにあるのかを、最初に切り分けたい。`tailscale ping` は、OS の `ping` とは別に、Tailscale の層で相手に届くかを確かめるコマンドである。

```console
$ tailscale ping server
pong from server (100.64.0.2) via 198.51.100.20:60176 in 0s
```

応答の行にある `via` のあとが、通信の経路である。IP アドレスとポートが出ていれば、相手に直接つながっている。この例の二台は同じ Docker ネットワークにいるので、最初から直接つながった。

NAT を挟んだ二台では、事情が違う。通信を始めたばかりの数回は DERP を経由し、そのあいだに NAT 越えで直接の経路を探して、見つかると切り替わる。経路が DERP のときは、`via DERP(tok)` のように、中継するサーバーの名前が出る。`tailscale ping` は既定で、直接の経路が確立するか、10 回送るまで続ける。

## 回数と種類を変える

`-c` は送る回数で、`0` なら止めるまで続ける。`--until-direct=false` を付けると、直接の経路が決まったあとも続ける。OS の `ping` と同じように ICMP のレベルで確かめたいときは `--icmp`、Tailscale のメッセージだけで確かめたいときは `--tsmp` を付ける。

```console
$ tailscale ping -c 2 --until-direct=false server
pong from server (100.64.0.2) via 198.51.100.20:60176 in 0s
pong from server (100.64.0.2) via 198.51.100.20:60176 in 0s
$ tailscale ping -c 1 --tsmp server
pong from server (100.64.0.2, 46590) via TSMP in 10ms
```

**`tailscale ping` が通るのに、OS の `ping` が通らないときは、相手のファイアウォールを疑う。** `tailscale ping` は、両端の OS のネットワークスタックにパケットを入れないので、OS のファイアウォールには止められない。

## 通信の質を調べる

端末の置かれたネットワークの様子は、`tailscale netcheck` でまとめて見られる。STUN で自分の外向きの IP アドレスを調べ、DERP との遅延を測る。結果は、ネットワークによって大きく変わる。

```console
$ tailscale netcheck

Report:
	* Time: 2026-12-04 13:29:25.058290136Z
	* UDP: true
	* IPv4: yes, 203.0.113.7:21675
	* IPv6: no, but OS has support
	* MappingVariesByDestIP: false
	* PortMapping: 
	* CaptivePortal: false
	* Nearest DERP: Tokyo
	* DERP latency:
		- tok: 8.5ms   (Tokyo)
		- hkg: 61.1ms  (Hong Kong)
		- sin: 89ms    (Singapore)
		- syd: 116.1ms (Sydney)
		- lax: 123.8ms (Los Angeles)
		- sfo: 125.3ms (San Francisco)
		- sea: 144.3ms (Seattle)
		- den: 144.4ms (Denver)
		- dfw: 151.7ms (Dallas)
		- bom: 152.8ms (Mumbai)
		- ord: 154.3ms (Chicago)
		- tor: 169.4ms (Toronto)
		- nyc: 172.3ms (New York City)
		- mia: 181.6ms (Miami)
		- iad: 195.7ms (Ashburn)
		- lhr: 243.9ms (London)
		- par: 246.9ms (Paris)
		- ams: 249.5ms (Amsterdam)
		- fra: 253.5ms (Frankfurt)
		- mad: 268ms   (Madrid)
		- waw: 268.7ms (Warsaw)
		- nue: 274.6ms (Nuremberg)
		- hel: 285.3ms (Helsinki)
		- dbi: 336.3ms (Dubai)
		- jnb: 374.5ms (Johannesburg)
		- nai: 379.5ms (Nairobi)
		- sao: 379.6ms (São Paulo)
```

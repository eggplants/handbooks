# Findings: 所見とレポートを読む

タスクが `Done` になった。次に確かめるのは、見つかったと書かれているものが、ほんとうに見つかったのかである。所見を書いたのは LLM で、LLM は根拠の弱いことも、もっともらしい文章で書くことがある。所見の名前や説明の文を信じる前に、証拠の欄を読む。

## 所見の一覧

サイドバーの「Findings」を開くと、すべてのタスクの所見が一つの表にまとまる。ページの見出しは「Vulnerabilities」である。

![所見の一覧。上に件数のタイル、中ほどに絞り込みの欄、下に表がある。表の一行目の所見は Low で、状態は Confirmed である](../images/screen-findings.png)

上のタイルは、所見の総数、状態が `Pending` のもの、重大度が `Critical`、`High`、`Medium`、`Low` のものの件数である。表の絞り込みには、本文の検索、重大度のボタン、状態、種別、タスクがあり、並び順は重大度か時刻から選べる。右上の「All vulnerabilities」「By task」「By asset」で、表の見せ方を、一覧、タスクごと、資産ごとに切り替えられる。

## 一件を読む

表の名前を押すと、所見の詳細が開く。

![所見の詳細。Summary、Finding retest、Evidence / PoC が左に並び、右の Status のカードに重大度、状態、種別、タスク、発見の時刻がある](../images/screen-finding-detail.png)

読む順番はまず「Evidence / PoC」である。ワーカーが記録した、コマンドの出力や応答がそのまま出る。この例では、`curl` が受け取った応答の先頭が載っていて、`Server: BaseHTTP/0.6 Python/3.12.16` の行がある。「Summary」が述べる、Server ヘッダーが実装とバージョンを名乗っているという主張は、この一行で確かめられる。証拠の欄が空だったり、主張と合わなかったりする所見は、信用しない。

その下の「Linked traffic」には、所見に結びつけた通信の記録が並ぶ。この例では 0 件で、証拠はワーカーが貼った文字列だけである。通信の記録と所見を結びつける方法は、[「Traffic: 通信を記録して証拠にする」](../results/traffic.md)で説明する。

## 状態を決める

所見の状態は、人が振り分けるためのもので、エージェントが作った所見は `Pending` から始まる。表の「Status」か、詳細の右のカードで、九つの状態から選ぶ。

![Status のドロップダウン。Pending、In progress、Confirmed、Resolved、Fixed、False positive、Ignored、Duplicate、Risk accepted の九つが並ぶ](../images/screen-findings-status.png)

| 状態 | 使いどころ |
|---|---|
| Pending | 新しい所見。まだ誰も見ていない |
| In progress | 対応している |
| Confirmed | 確かめて、本物と判断した。まだ直っていない |
| Resolved | 対応が済んだ |
| Fixed | 直した |
| False positive | 誤検知だった |
| Ignored | 対応しないと決めた |
| Duplicate | ほかの所見と同じもの |
| Risk accepted | 危険を承知で、そのままにする |

重大度も詳細のカードのドロップダウンで変えられる。LLM が付けた重大度が、証拠に見合わないと思ったときに直す。

## タスクのレポート

タスクの詳細の「Report」のタブには、タスクで見つかった所見と資産をまとめた、Markdown の報告書が出る。

![タスクの Report のタブ。見出しと項目名が韓国語の Markdown で、所見の名前、概要、PoC がまとまっている](../images/screen-task-report.png)

この報告書の見出しと項目名は韓国語である。画面の言語を英語にしていても、`ARTEX_LANG` を設定しても変わらない。「침투 테스트 보고서」は侵入テストの報告書、「요약」は要約、「취약점」は脆弱性、「증거」は証拠の意味である。所見の中身（名前、概要、証拠）は、エージェントが書いた言語のままで出る。見出しの一覧と、書き出しの方法は、[「レポート: 所見ごとの報告書」](../results/reports.md)にある。

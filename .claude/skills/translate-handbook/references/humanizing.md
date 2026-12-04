# 英語を人間らしく整える

訳した英語に残る「AI の書いた文のような」調子を、sloptrim（<https://github.com/seyedehsanhadi/sloptrim>、Apache-2.0）の観点で取り除く。sloptrim は、AI が書きがちな 71 のパターンの目録と、それを検出するローカルのスクリプトである。

ここでの目的は、検出器のスコアを下げることではない。具体的な主語と動詞で、文の長さに変化があり、盛らず、読者に必要なことだけを言う、技術文書の英語にすることである。

## 使い方

1. `scripts/install_sloptrim.sh` で、固定したバージョン（v0.9.7）を `$REPO/refs/sloptrim/` に置く。リポジトリの管理外で、実行はしない。
2. 最初に一度、`refs/sloptrim/SKILL.md` の「Critical content preservation」と「Style profiles」を読む。パターンの言い回しと Before / After が必要になったときは、`refs/sloptrim/references/patterns.md` の該当の節を読む。
3. ページを訳し終えるたびに、次の観点で英語を読み直し、直す。直したら、そのページに `check_translation.py` をかけて、構造が崩れていないことを確かめる。

## 翻訳に合わせた設定

sloptrim は「書かれた文章を書き直す」道具なので、翻訳では次のように読み替える。

| sloptrim | この翻訳での扱い |
|---|---|
| スタイルの自動選択 | 「Plain / clear」（Zinsser）にそろえる。短い語、具体的な名詞と能動の動詞、一文に一つの考え。リファレンスのページは「2000s textbook」（中立で、売り込まない）に寄せてよい |
| 保守モードと大胆モード | 常に保守モード。一人称の意見、脱線、冗談、わざとの崩しを足さない。「人間らしい」とは、人間の技術文書の書き手がするように具体的に書くことで、癖を演じることではない |
| 導入の予告と結びの再確認を削る、箇条書きを散文にする、三項目を崩す | 従わない。構造は ja が決めている。ja にない予告や締めを英語に足さないことだけは守る |
| 出力を黙る、ファイルをその場で書き換える | 適用しない。ここでは観点の一覧として読む |
| 1.25 倍の語数の上限 | 原文の事実の量を超えないという意味で守る。ja にない説明を足さない。整える前の英語より増やさない |

sloptrim の「内容を保つ」規則は、翻訳でもそのまま重要である。直したあとに、次を ja と見比べる。

- 数字、単位、固有名詞、コマンド名が変わっていない。数字が別の名詞に付け替わっていない。
- 帰属（「〜によると」）と保留（`can`、`may`、`typically`）が、足されても消されてもいない。
- 順位、順序、同時といった関係が残っている。
- 批判が賞賛になっていない（「〜にすぎない」が `provides` に化けていない）。
- プレースホルダー（`<name>`、`{{…}}`）は一字も変わっていない。

## 英語で見直す観点

sloptrim の目録のうち、技術文書の翻訳で出やすいものを選んだ。番号は patterns.md の節である。

### 語

- 飾りの語（#1、#3）: `crucial`、`pivotal`、`robust`、`seamless`、`leverage`、`utilize`、`facilitate`、`delve`、`tapestry`、`testament`、`navigate`（比喩として）、`vibrant`、`powerful`（中身のない）。`use`、`help`、`run`、`important`、具体的な性質に替える。
- 売り込みの動詞（#2）: `supercharge`、`unlock`、`game-changer`、`take X to the next level`。
- 決まり文句の形容（#4、#5）: `simple yet powerful`、`out-of-the-box`、`battle-tested`。技術的な複合語（`read-only`、`case-insensitive`）は変えない。
- 同じ物を言い換え続ける（#8）: ツールを `tool`、`utility`、`solution`、`platform` と呼び分けない。訳語表の語に固定する。

### 文の形

- `not only X but also Y`、`It's not X, it's Y`（#17、#18）が、ja の「〜だけでなく」「〜ではなく」から機械的に出ていないか。区別が本当に必要なとき（ja の「ディレクトリではなくファイル」）だけ残す。
- 文末の `, ensuring …`、`, allowing you to …`、`, making it easy to …`（#16）。事実としての結果は残し、飾りの付け足しは削る。
- 予告と宣言（#31）: `Let's dive into`、`In this section, we will`、`As we will see`。ja が場面から入っているなら、英語も場面から入る。
- 空の転換（#20）、挿入の評価（#23）: `It's worth noting that`、`Importantly,`、`Notably,`、`Note that`。言う価値があるなら、その事実を直接言う。
- `in order to`、`it is possible to`、`there is/are … that`、`is able to`: `to`、`you can`、能動の文にする（#19、#51）。
- 助動詞と保留の重なり（#54）: `may potentially`、`might possibly`。ja の保留は一つなら、英語も一つにする。
- 三語の形容詞のならび（#7）。ja にない三つ組を作らない。

### 拍

- 同じ長さの文が続かない（#40、#41）。短い文を一つ挟む。ただし、長さを変えるために ja にない文を足さない。
- 同じ語で文を始め続けない（#42）。`You can … You can … You can …` は、主語を変えるか、文を合わせる。
- em ダッシュは一段落に一つまで（#58）。コロンか文の分割で足りるものが多い。
- 太字の乱用（#56）、絵文字（#57）はない。太字は ja と同じ箇所だけ。

### 日本語から訳した英語に出やすいこと

- 受身の連続（`is performed`、`is created`、`is displayed`）。主語を立てる。
- 名詞を重ねた句（`the execution of the configuration file reading`）。動詞に戻す。
- 日本語の「〜することができる」をそのまま `is able to` と訳す。`can` か、主語を変える。
- 日本語の並列の「〜や〜など」を毎回 `such as … and so on` と訳す。列挙が閉じていれば `and`、開いていれば `such as` を一度だけ。
- 読点で区切られた長い連用中断をそのまま一文にする。意味の区切りで切る。
- 敬体や婉曲の名残（`it may be a good idea to`）。ja が助言なら `you should`、事実なら断定する。

## 検出器（任意）

`refs/sloptrim/scripts/detect.py` は、ファイルを読んで、パターンごとの該当箇所と 0〜100 のスコア（`ai_tell_score`）を JSON で返す。標準ライブラリだけの Python で、ネットワークにも出ないと、README に書かれている（固定した v0.9.7 の README を確かめた）。ここでの観点の番号と節の名前も、v0.9.7 のものである。

ただし、これは第三者のコードを実行することになる。次の順に進める。

1. 実行してよいかをユーザーに確かめる。確かめられない、または許可されなければ、実行しない。上の観点を目で読むだけで足りる。`check_translation.py` にも、同じ目録の一部（飾りの語、em ダッシュ）を点検する WARN が入っている。
2. 許可されたら、`detect.py` に一度目を通してから（標準ライブラリの `import` だけか、`subprocess` や `socket`、`eval` がないか、ファイルへ書き込んでいないかを `grep` で確かめるだけでも足りる）、`scripts/slop_report.py <本>` で一ページずつ実行する。これは `python3 -I refs/sloptrim/scripts/detect.py <ページ>` を呼んで、スコア、帯、該当パターンを一覧にするだけのスクリプトである。`--clean`（文字の掃除）は使わない。コードの外の文字を変えるので、ページのコードと表を壊すおそれがある。
3. スコアが `clean`（20 以下）のページは書き換えない。それ以上のページは、該当箇所を上の観点で直す。直したら、もう一度かける。二回までにする。
4. スコアは、そのページの文の傾向を測るものにすぎない。書き手が人かAIかを判定するものではなく、検出されないことが目的でもない。Markdown 全体や、コードの多いページでは、数字が当てにならない。
5. 検出器が拾わない目録の項目（#7、#28、#29、#43、#45、#49、#52、#53）は、読んで直す。

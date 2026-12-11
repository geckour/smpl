# smpl

[English](README.md)

折れ線 (ローポリ) のフォント。Noto Sans Thin と Noto Sans JP・KR・SC・TC・HK Thin の字形を塗って細線化し、中心線を折れ線に単純化して、一定の太さの線として組み立てる。
Noto と同じく、地域ごとに 5 つのファミリーに分ける: JP (日本語)・KR (韓国語)・SC (簡体字)・TC (台湾の繁体字)・HK (香港の繁体字)。どのファミリーも、英字 (ラテン・ギリシャ・キリル文字) は Noto Sans から、ほかの字はその地域の Noto Sans の字形 (同じ漢字でも地域ごとに形が違う) から作る。
字数の少ないアルファベット (ヘブライ・アルメニア・ジョージア・チェロキー・エチオピア文字) は、5 つのファミリーに共通で、Noto Sans Hebrew・Armenian・Georgian・Cherokee・Ethiopic から作る。元のフォントの GSUB・GPOS (記号の位置合わせ・カーニング・チェロキーの別の形・エチオピアの数字のつながる形など) は全部引き継ぐ。
ほかの文字は、Noto と同じく文字ごとに別のファミリー (英字 + その文字。CJK と縦書きはない) にする: Thai (タイ文字。輪のない形)・Thai Looped (輪のある形)・Lao (ラオ文字。輪のない形)・Lao Looped (輪のある形)・Bengali (ベンガル文字。アッサム語の字も)・Devanagari (デーヴァナーガリー。ヴェーダの記号も)・Gujarati (グジャラート文字)・Gurmukhi (グルムキー文字。パンジャーブ語)・Tamil (タミル文字)・Telugu (テルグ文字)・Kannada (カンナダ文字)・Malayalam (マラヤーラム文字)・Oriya (オリヤー文字。オディア語)・Sinhala (シンハラ文字)・Myanmar (ミャンマー文字。シャン語・モン語などの字も)・Khmer (クメール文字)・Arabic (アラビア文字。ペルシャ語・ウルドゥー語などの字も)。Noto Sans Thai・Thai Looped・Lao・Lao Looped・Bengali・Devanagari・Gujarati・Gurmukhi・Tamil・Telugu・Kannada・Malayalam・Oriya・Sinhala・Myanmar・Khmer・Arabic から作り、GSUB・GPOS は全部引き継ぐ。ベンガル文字・デーヴァナーガリー・グルムキー文字は、字の上の横線が隣の字とつながるように、元のフォントで字の端に届く横線の端を、どの太さでも送り幅の外へ元と同じだけ出るまで延ばす。横線は、ファミリーごとに決めた高さにそろえ、水平に延ばす。アラビア文字も、字と字をつなぐ線の端を同じく延ばす (高さをそろえるのは、端から続くほぼ水平な線だけ)。元のフォントで同じ字形を指す字 (アラビア文字のふつうの字と表示用の独立形など) は、同じ字形を指す。英字の記号のうち CJK のファミリーでは日本語などの側の字形を使うもの (“ ” – … × など 97 字) も、Noto Sans から入れる。行の高さは Noto Sans とその文字のフォントから決める。
ハングルは、小さく平たい丸 (ㅗ ㅜ に挟まれた ㅇ など) が三角形やひし形につぶれないよう、単純化で面積が大きく減った輪だけを細かく引き直す。
タイ・ラオ文字のうち、上の辺の小さなくぼみや下のぎざぎざで見分ける字 (ด と ต・ช と ซ・ດ と ຕ など 12 字) は、くぼみが平らになって同じ形にならないよう、細かく単純化する (`tools/tolerances.tsv`)。
中心線では表せない塗りの字 (● ■ ★ など) は、Noto の可変フォントの字形を線の太さに合うウェイトで入れる。塗りの部分のある字のうち ¶ ⁋ ᴥ ᵜ は、塗りの部分を外周の輪だけ残してくり抜いてから線にする (`tools/tolerances.tsv`)。グジャラート文字の、線の端や付け根の塗りの玉も、同じくくり抜いて小さな輪にする (そのまま線にすると玉が消え、મ が પ と同じ形になる)。グルムキー文字の涙形の玉と、オリヤー文字の線の端の玉と、ミャンマー文字の点の付いた形 (子音 + U+FE00) の点と、クメール文字の ង などの小さな点と、デーヴァナーガリー (म が प と同じ形にならないように) とベンガル文字の線の端や付け根の玉も同じくくり抜く (グルムキーの細い玉は輪にならず、消える。ミャンマーとベンガルの行は ◌ を含むので `tools/tolerances-myanmar.tsv`・`tools/tolerances-bengali.tsv` に、デーヴァナーガリーの行はほかの文字にもある ꠳ ꠴ ꠵ を含むので `tools/tolerances-devanagari.tsv` に分ける)。
縦書きは、ファミリーごとに元の Noto Sans から引き継ぐ: 縦組み用の字形 (右上に寄せた小書きのかな・回した ー 〜 など) も同じ作り方で線にし、vert・vrt2 の置き換え・縦の送りと原点 (vhea・vmtx)・BASE を元のとおりに入れる。
名前は smpl。ファミリー名は「smpl JP」「smpl Thai Looped」などで、ファイルは `smplJP-Regular.ttf`・`smplJP[wght].ttf`・`smplThaiLooped-Regular.ttf` など。

## 入手

[Releases](../../releases) に、ファミリーごとの ZIP を置く。中身は、可変フォント `smpl<ファミリー>[wght].ttf`・`static/` に固定の 3 つ (Light・Regular・Bold)・`webfonts/` にウェブ用の WOFF2・`OFL.txt`。可変フォントと固定のフォントは同じファミリー名なので、どちらか一方を入れる。

## 作り方

```bash
bash tools/glyphs.sh   # 中心線を build/ に書き出す (15 分ほど。bash tools/glyphs.sh Kannada や bash tools/glyphs.sh JP のようにファミリーを選ぶと、そのファミリーだけの字を書き出す)
bash tools/all.sh      # ファミリーごとに 3 つの太さ (Light・Regular・Bold) と可変フォントを組み立て、字ごとの検査と OTS をかけて、見本を描く (22 のファミリーで 1 時間半ほど。bash tools/all.sh SC や bash tools/all.sh Thai Lao のようにファミリーを選べる)
python3 -I tools/package.py build   # 配る ZIP をファミリーごとに build/dist/ に作る (可変フォント・static/ に固定の 3 つ・webfonts/ に WOFF2・OFL.txt)
```

- 字数の少ないアルファベットと文字ごとのファミリーの文字の GSUB・GPOS は、`tools/check_layout.py` が同じ文を元のフォントと HarfBuzz (`hb-shape`) で組んで比べる (`all.sh` から呼ぶ)

- 要るもの: `kotlinc` と `kotlin` (Java は Android Studio の JBR)・Python 3 と fontTools・skia-pathops・pyclipper・Pillow (libraqm 付き)・numpy・opentype-sanitizer・HarfBuzz の `hb-shape`。Python は既定で `python3` を使い、`PYTHON=<python のパス>` で変えられる (仮想環境に入れたときは `PYTHON=<仮想環境>/bin/python bash tools/all.sh` のように)
- 塗りの字の一覧 (`tools/noto-glyphs-<地域>.txt`) は `tools/filled.py` で書き直す (`all.sh` からは呼ばない。ファミリーの字が変わったときに走らせる): `tools/filled.py build fonts/NotoSansJP-Thin.otf`・`tools/filled.py build fonts/NotoSansKR-Thin.otf kr,hangul tools/noto-glyphs-kr.txt`・`tools/filled.py build fonts/NotoSansSC-Thin.otf sc tools/noto-glyphs-sc.txt` (TC・HK も同じ)・文字ごとのファミリーの英字の記号は `tools/filled.py build fonts/NotoSans-Thin.ttf latinshared tools/noto-glyphs-latinshared.txt`
- 道具ごとの説明は、各ファイルの頭にある

## ファイル

- `tools/`: 道具。`Skeleton.kt` (細線化・線をたどる・単純化) と `FontGlyphs.kt` (中心線を書き出す)。線をたどる所は、細線化で 2 画素の太さに残った所で線が途切れないようにしてある
- `fonts/`: 元のフォント (下の表)
- `build/`: 出力 (Git に入れない)。配る ZIP は `build/dist/`
- `LICENSE`: 道具のコードのライセンス (GNU AGPL v3)

## 元のフォント

| ファイル | フォント・バージョン | 入手元 | 使い道 |
| - | - | - | - |
| `NotoSans-Thin.ttf` | Noto Sans Thin 2.015 | `notofonts/notofonts.github.io` の `fonts/NotoSans/unhinted/ttf/` | 英字の組の中心線・カーニング |
| `NotoSansJP-Thin.otf` | Noto Sans JP Thin 2.004 | `notofonts/noto-cjk` の `Sans/SubsetOTF/JP/` | JP のファミリーの中心線・縦書き (縦の字形・vert と vrt2・縦の送りと原点・BASE) |
| `NotoSansKR-Thin.otf` | Noto Sans KR Thin 2.004 | `notofonts/noto-cjk` の `Sans/SubsetOTF/KR/` | KR のファミリーの中心線・縦書き |
| `NotoSansSC-Thin.otf` | Noto Sans SC Thin 2.004 | `notofonts/noto-cjk` の `Sans/SubsetOTF/SC/` | SC のファミリーの中心線・縦書き |
| `NotoSansTC-Thin.otf` | Noto Sans TC Thin 2.004 | `notofonts/noto-cjk` の `Sans/SubsetOTF/TC/` | TC のファミリーの中心線・縦書き |
| `NotoSansHK-Thin.otf` | Noto Sans HK Thin 2.004 | `notofonts/noto-cjk` の `Sans/SubsetOTF/HK/` | HK のファミリーの中心線・縦書き |
| `NotoSansHebrew-Thin.ttf` | Noto Sans Hebrew Thin 3.001 | `notofonts/notofonts.github.io` の `fonts/NotoSansHebrew/unhinted/ttf/` | 字数の少ないアルファベットの組の中心線・GSUB と GPOS |
| `NotoSansArmenian-Thin.ttf` | Noto Sans Armenian Thin 2.008 | 同じく `fonts/NotoSansArmenian/unhinted/ttf/` | 同じ |
| `NotoSansGeorgian-Thin.ttf` | Noto Sans Georgian Thin 2.005 | 同じく `fonts/NotoSansGeorgian/unhinted/ttf/` | 同じ |
| `NotoSansCherokee-Thin.ttf` | Noto Sans Cherokee Thin 2.001 | 同じく `fonts/NotoSansCherokee/unhinted/ttf/` | 同じ |
| `NotoSansEthiopic-Thin.ttf` | Noto Sans Ethiopic Thin 2.102 | 同じく `fonts/NotoSansEthiopic/unhinted/ttf/` | 同じ |
| `NotoSansThai-Thin.ttf` | Noto Sans Thai Thin 2.002 | 同じく `fonts/NotoSansThai/unhinted/ttf/` | Thai のファミリーの中心線・GSUB と GPOS・行の高さ |
| `NotoSansThaiLooped-Thin.ttf` | Noto Sans Thai Looped Thin 2.000 | 同じく `fonts/NotoSansThaiLooped/unhinted/ttf/` | Thai Looped のファミリーの同じもの |
| `NotoSansLao-Thin.ttf` | Noto Sans Lao Thin 2.003 | 同じく `fonts/NotoSansLao/unhinted/ttf/` | Lao のファミリーの同じもの |
| `NotoSansLaoLooped-Thin.ttf` | Noto Sans Lao Looped Thin 1.002 | 同じく `fonts/NotoSansLaoLooped/unhinted/ttf/` | Lao Looped のファミリーの同じもの |
| `NotoSansBengali-Thin.ttf` | Noto Sans Bengali Thin 3.011 | 同じく `fonts/NotoSansBengali/unhinted/ttf/` | Bengali のファミリーの同じもの |
| `NotoSansDevanagari-Thin.ttf` | Noto Sans Devanagari Thin 2.007 | 同じく `fonts/NotoSansDevanagari/unhinted/ttf/` | Devanagari のファミリーの同じもの |
| `NotoSansGujarati-Thin.ttf` | Noto Sans Gujarati Thin 2.106 | 同じく `fonts/NotoSansGujarati/unhinted/ttf/` | Gujarati のファミリーの同じもの |
| `NotoSansGurmukhi-Thin.ttf` | Noto Sans Gurmukhi Thin 2.004 | 同じく `fonts/NotoSansGurmukhi/unhinted/ttf/` | Gurmukhi のファミリーの同じもの |
| `NotoSansTamil-Thin.ttf` | Noto Sans Tamil Thin 2.004 | 同じく `fonts/NotoSansTamil/unhinted/ttf/` | Tamil のファミリーの同じもの |
| `NotoSansTelugu-Thin.ttf` | Noto Sans Telugu Thin 2.005 | 同じく `fonts/NotoSansTelugu/unhinted/ttf/` | Telugu のファミリーの同じもの |
| `NotoSansKannada-Thin.ttf` | Noto Sans Kannada Thin 2.006 | 同じく `fonts/NotoSansKannada/unhinted/ttf/` | Kannada のファミリーの同じもの |
| `NotoSansMalayalam-Thin.ttf` | Noto Sans Malayalam Thin 2.104 | 同じく `fonts/NotoSansMalayalam/unhinted/ttf/` | Malayalam のファミリーの同じもの |
| `NotoSansOriya-Thin.ttf` | Noto Sans Oriya Thin 2.007 | 同じく `fonts/NotoSansOriya/unhinted/ttf/` | Oriya のファミリーの同じもの |
| `NotoSansSinhala-Thin.ttf` | Noto Sans Sinhala Thin 3.000 | 同じく `fonts/NotoSansSinhala/unhinted/ttf/` | Sinhala のファミリーの同じもの |
| `NotoSansMyanmar-Thin.ttf` | Noto Sans Myanmar Thin 2.107 | 同じく `fonts/NotoSansMyanmar/unhinted/ttf/` | Myanmar のファミリーの同じもの |
| `NotoSansKhmer-Thin.ttf` | Noto Sans Khmer Thin 2.004 | 同じく `fonts/NotoSansKhmer/unhinted/ttf/` | Khmer のファミリーの同じもの |
| `NotoSansArabic-Thin.ttf` | Noto Sans Arabic Thin 2.013 | 同じく `fonts/NotoSansArabic/unhinted/ttf/` | Arabic のファミリーの同じもの |
| `NotoSansJP-VF.ttf` | Noto Sans JP 2.004 (可変。wght 100〜900) | `google/fonts` の `ofl/notosansjp/NotoSansJP[wght].ttf` | 塗りの字 (JP のファミリー) |
| `NotoSansKR-VF.ttf`・`NotoSansSC-VF.ttf`・`NotoSansTC-VF.ttf`・`NotoSansHK-VF.ttf` | Noto Sans KR・SC・TC・HK 2.004 (可変。wght 100〜900) | `google/fonts` の `ofl/notosans{kr,sc,tc,hk}/NotoSans{KR,SC,TC,HK}[wght].ttf` | 塗りの字 (KR・SC・TC・HK のファミリー) |
| `NotoSans-VF.ttf` | Noto Sans 2.015 (可変。wght・wdth) | `google/fonts` の `ofl/notosans/NotoSans[wdth,wght].ttf` | 塗りの字 (英字の組) |

## ライセンス

- 元のフォントは SIL Open Font License 1.1 (ライセンス文は `fonts/` の `*-OFL.txt` と `NotoSansCJK-LICENSE.txt`)。Noto Sans JP・KR・SC・TC・HK の著作権表示は 'Source' を予約フォント名にしている (5 つの表示は同じ)。Noto Sans Hebrew・Armenian・Georgian・Cherokee・Ethiopic のライセンス文は `google/fonts` の `ofl/notosans<文字>/OFL.txt` で、頭の著作権の行は、使っている Thin の表示 (name の 0 番) に合わせた (Hebrew だけ 2022 → 2024)。Noto Sans Thai・Thai Looped・Lao・Lao Looped・Bengali・Devanagari・Gujarati・Gurmukhi・Tamil・Telugu・Kannada・Malayalam・Oriya・Sinhala・Myanmar・Khmer・Arabic も同じ所のもの (頭の行は Thin の表示と同じ。Bengali だけ 2022 → 2025 に合わせた)
- 作ったフォントも元のフォントから作ったものなので OFL 1.1 に従う。著作権の欄には元のフォントの表示 (CJK のファミリーは Noto Sans・字数の少ないアルファベットの 5 つ・Adobe、文字ごとのファミリーは Noto Sans とその文字のフォント) と、最後に「Copyright 2026 geckour.」を入れている。予約フォント名は足していない
- 配る ZIP には、そのファミリーの著作権の行と OFL 1.1 の本文を書いた `OFL.txt` を入れる (`tools/package.py`)
- 道具のコード (`tools/`) は GNU Affero General Public License v3.0 (`LICENSE`)。フォントには当たらない (フォントは上の OFL 1.1)

#!/bin/bash
# 全部の字で 3 つの太さと可変フォントを組み立て (線端は平ら・角は尖らせる・塗りの字は Noto の字形)、字ごとに検査し、見本を描く。出力は build/
# (中心線は tools/glyphs.sh で、塗りの字の一覧は tools/filled.py で、先に書いておく)
# 使い方: リポジトリのどこからでも bash tools/all.sh (Python は PYTHON で変えられる。既定は ~/.venvs/plabo の Python)
set -eo pipefail
cd "$(dirname "$0")/.."
F=tools; N=fonts; B=build; P="${PYTHON:-$HOME/.venvs/plabo/bin/python} -I"
# 韓国語の組 (kr) は 12-09 から。BASE は、Noto Sans JP のものにハングル (hang) を足した Noto Sans KR のものから
$P $F/build_font.py $B --sets latin,jp,kr,vert --noto $N/NotoSansJP-VF.ttf --noto-latin $N/NotoSans-VF.ttf --latin-layout $N/NotoSans-Thin.ttf \
  --vertical $N/NotoSansJP-Thin.otf --base-table $N/NotoSansKR-Thin.otf --variable
$P $F/verify_font.py $B PlaboLineDraft-Light.ttf 30
$P $F/verify_font.py $B PlaboLineDraft-Regular.ttf 60
$P $F/verify_font.py $B PlaboLineDraft-Bold.ttf 100
# 可変フォント: 間の太さの点が型どおりか (点ごとのずれ)、と、間の太さを切り出して重なりを除いたものの検査
$P $F/check_variable.py $B "PlaboLineDraft[wght].ttf" 350 550
$P $F/instance_font.py "$B/PlaboLineDraft[wght].ttf" 350 $B/Instance-350.ttf
$P $F/instance_font.py "$B/PlaboLineDraft[wght].ttf" 550 $B/Instance-550.ttf
$P $F/verify_font.py $B Instance-350.ttf 45
$P $F/verify_font.py $B Instance-550.ttf 80
# 英字の記号の位置合わせ (mark・mkmk のアンカーが、字のずらし分だけ動いているか)
$P $F/check_marks.py $B PlaboLineDraft-Light.ttf PlaboLineDraft-Regular.ttf PlaboLineDraft-Bold.ttf Instance-350.ttf Instance-550.ttf
# ブラウザがウェブフォントを読み込むときの検査 (OTS): TTF・WOFF・WOFF2 で通るか・通したあとも意味が同じか
$P $F/check_ots.py $B "PlaboLineDraft[wght].ttf" PlaboLineDraft-Light.ttf PlaboLineDraft-Regular.ttf PlaboLineDraft-Bold.ttf
# 線端の比べ (tools/compare-chars.txt の字)
for caps in round flat flat-miter; do
  $P $F/build_font.py $B --sets latin,jp --only $F/compare-chars.txt --caps $caps --name Caps-$caps --weights Bold
done
$P $F/specimen.py $B overview
$P $F/specimen.py $B kanji
$P $F/specimen.py $B variable
$P $F/specimen.py $B latin
$P $F/specimen.py $B vertical

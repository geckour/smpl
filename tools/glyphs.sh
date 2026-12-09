#!/bin/bash
# 中心線を書き出す: 英字の組 (Noto Sans Thin)・日本語の組 (Noto Sans JP Thin の全部の字と縦書きの字形)・韓国語の組 (Noto Sans KR Thin のハングル) を、
# 許容 6% で (字ごとの許容は tools/tolerances.tsv)。
# 出力は build/。比べる見本のために、英字の組とかなを許容 3%・2% でも書き出す
# 使い方: リポジトリのどこからでも bash tools/glyphs.sh (Python は PYTHON で変えられる。既定は ~/.venvs/plabo の Python)
set -eo pipefail
cd "$(dirname "$0")/.."
export JAVA_HOME="/Applications/Android Studio.app/Contents/jbr/Contents/Home"
F=tools; N=fonts; O=build; P="${PYTHON:-$HOME/.venvs/plabo/bin/python} -I"
mkdir -p $O
rm -rf $O/glyph-tool
kotlinc $F/Skeleton.kt $F/FontGlyphs.kt -d $O/glyph-tool 2>&1 | grep -E "error:" && exit 1 || true
test -d $O/glyph-tool
$P $F/charsets.py $O $N
run() { kotlin -J-Xmx6g -J-Djava.awt.headless=true -cp $O/glyph-tool FontGlyphsKt "$@" 2>&1 | grep -v WARNING | grep -v '^$' || true; }
# 英字の組だけ、ほかの線とつながらない小さい線 (チルダ・ブレーヴェなどの記号) を 3% に (12-09 のあなたの「1: a」。日本語の ゜ の丸などは変えない)。
# --rethin: 細線化で線が消えた・端が削れた字を、1 画素太らせて細線化し直す (12-09。英字の ⸌ ⸜ など。日本語の組も、あなたの「a」で
# × ※ 矢印などのために当てる)
run $N/NotoSans-Thin.ttf $O/latin-chars.txt 6 $O/latin.txt $F/tolerances.tsv 3 --rethin
run $N/NotoSansJP-Thin.otf $O/jp-chars.txt 6 $O/jp.txt $F/tolerances.tsv --rethin
# 縦書きの、cmap にない縦の字形 (縦組み用のかな・右上に寄せた小書きのかな・回した ー 〜 など。charsets.py が vert-glyphs.txt に書く) を、
# 字形の番号で (--glyphs)。許容は元の字のもの
run $N/NotoSansJP-Thin.otf $O/vert-glyphs.txt 6 $O/vert.txt $F/tolerances.tsv --rethin --glyphs
# 韓国語の組 (12-09)。--rings=3: 単純化で面積が 7 割より小さくなった輪 (閉じた線) だけを 3% で引き直す (ㅗ ㅜ に挟まれた小さく平たい ㅇ が
# 三角形やひし形になるため。12-09 のあなたの「2: a」と閾値の A。5 角形の丸と、線が 2 か所で付く丸 (요 여 など。輪にならない) は 6% のまま)
run $N/NotoSansKR-Thin.otf $O/kr-chars.txt 6 $O/kr.txt $F/tolerances.tsv --rethin --rings=3
for t in 3 2; do
  run $N/NotoSans-Thin.ttf $O/latin-chars.txt $t $O/latin-$t.txt - --rethin
  run $N/NotoSansJP-Thin.otf $O/kana-chars.txt $t $O/kana-$t.txt - --rethin
done
run $N/NotoSansJP-Thin.otf $O/kana-chars.txt 6 $O/kana.txt - --rethin

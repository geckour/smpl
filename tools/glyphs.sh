#!/bin/bash
# 中心線を書き出す: 英字の組 (Noto Sans Thin)・英字の記号の組 (同じ。12-10 から)・字数の少ないアルファベット (Noto Sans Hebrew・Armenian・
# Georgian・Cherokee・Ethiopic Thin。12-10 から)・文字ごとのファミリー (Noto Sans Thai・Thai Looped・Lao・Lao Looped・Bengali・Devanagari・Gujarati・Gurmukhi・Tamil・Telugu・Kannada・Malayalam・Oriya・Sinhala・Myanmar・Khmer・Arabic Thin。12-10 から)・
# 地域ごとのファミリー (JP・KR・SC・TC・HK。12-09 から Noto と同じ分け方) の字と縦書きの字形を、
# 許容 6% で (字ごとの許容は tools/tolerances.tsv)。
# 出力は build/。比べる見本のために、英字の組とかなを許容 3%・2% でも書き出す
# 使い方: リポジトリのどこからでも bash tools/glyphs.sh [ファミリー …] (Python は PYTHON で変えられる。既定は ~/.venvs/plabo の Python)。
#   ファミリーを選ぶと (12-11 から。あなたの「a」= 新しい文字を足すたびに全部を書き出さない。全部は 15 分ほどで、9 割ほどが CJK)、そのファミリー
#   だけの組を書き出す: 文字ごとのファミリー (Thai など) はその文字の字と字形、地域ごとのファミリー (JP など) はその地域の字と縦の字形 (KR は
#   ハングルも)。ほかのファミリーと共有する組 (英字の組・英字の記号の組・字数の少ないアルファベット) と比べる見本の組は、全部を書き出すときだけ
#   書く。中心線の道具 (Skeleton.kt・FontGlyphs.kt) や、ほかのファミリーの字の許容 (tolerances.tsv) を変えたときは、選ばずに全部を書き出す
set -eo pipefail
cd "$(dirname "$0")/.."
export JAVA_HOME="/Applications/Android Studio.app/Contents/jbr/Contents/Home"
F=tools; N=fonts; O=build; P="${PYTHON:-$HOME/.venvs/plabo/bin/python} -I"
# 文字ごとのファミリー (12-10 から。英字 + その文字。tools/alphabets.py の FAMILIES・tools/all.sh の SCRIPT_FAMILIES と同じ) と地域ごとのファミリー
SCRIPT_FAMILIES="Thai ThaiLooped Lao LaoLooped Bengali Devanagari Gujarati Gurmukhi Tamil Telugu Kannada Malayalam Oriya Sinhala Myanmar Khmer Arabic"
REGIONS="JP KR SC TC HK"
for A in "$@"; do
  if [[ " $SCRIPT_FAMILIES $REGIONS " != *" $A "* ]]; then
    echo "unknown family: $A (choose from $REGIONS $SCRIPT_FAMILIES, or give none to write everything)" >&2
    exit 1
  fi
done
mkdir -p $O
rm -rf $O/glyph-tool
kotlinc $F/Skeleton.kt $F/FontGlyphs.kt -d $O/glyph-tool 2>&1 | grep -E "error:" && exit 1 || true
test -d $O/glyph-tool
# 字の一覧は、ファミリーを選んだときも全部を書く (15 秒ほど。中身は選んだファミリーのほかは変わらない)
$P $F/charsets.py $O $N
run() { kotlin -J-Xmx6g -J-Djava.awt.headless=true -cp $O/glyph-tool FontGlyphsKt "$@" 2>&1 | grep -v WARNING | grep -v '^$' || true; }
# GSUB・GPOS を全部引き継ぐ文字: 字 (alpha-<文字>.txt) と、置き換えで届く cmap にない字形 (charsets.py が alpha-<文字>-forms-glyphs.txt に
# 書く。alpha-<文字>-forms.txt) を、英字の組と同じ設定で
# 2 つ目から後ろの引数は FontGlyphsKt にそのまま渡す。字ごとの許容の表は TOL で替えられる (既定は tools/tolerances.tsv。12-11 から)
alphabet() {
  a=$(echo $1 | tr A-Z a-z)
  run $N/NotoSans$1-Thin.ttf $O/alpha-$a-chars.txt 6 $O/alpha-$a.txt "${TOL:-$F/tolerances.tsv}" 3 --rethin "${@:2}"
  if [ -s $O/alpha-$a-forms-glyphs.txt ]; then
    run $N/NotoSans$1-Thin.ttf $O/alpha-$a-forms-glyphs.txt 6 $O/alpha-$a-forms.txt "${TOL:-$F/tolerances.tsv}" 3 --rethin --glyphs "${@:2}"
  else
    : > $O/alpha-$a-forms.txt
  fi
}
# 文字ごとのファミリーの字と字形 (build_font.py は alpha-<文字>・alpha-<文字>-forms の組で読む)
script_family() {
  case $1 in
    # グジャラート文字 (12-10 のあなたの「a で進めてください」= 試作 B): 塗りの玉 (tools/tolerances.tsv の hollow) だけをくり抜き (--hollow-open=15。
    # ヌクタの点は残す)、くり抜いてできた小さな輪だけを 1% で引き直す (--rings=1 --rings-hollowed。6% では輪がつぶれて線になる)
    Gujarati) alphabet $1 --hollow-open=15 --rings=1 --rings-hollowed ;;
    # グルムキー文字 (12-10 のあなたの「a で進めてください」= 試作 B): 涙形の玉を、グジャラートと同じ引数でくり抜く (細い玉は輪にならず、玉のある 16 字形のうち 8 が輪になる)
    Gurmukhi) alphabet $1 --hollow-open=15 --rings=1 --rings-hollowed ;;
    # オリヤー文字 (12-11 のあなたの「a で進めてください」= 試作 B): 線の端の塗りの玉を、グジャラートと同じ引数でくり抜く (玉のある 65 字形のうち 60 が変わる)
    Oriya) alphabet $1 --hollow-open=15 --rings=1 --rings-hollowed ;;
    # ミャンマー文字 (12-11 のあなたの「a で進めてください」= 試作 B): 点の付いた形 (子音 + U+FE00) の塗りの点を、グジャラートと同じ引数でくり抜く。
    # 元の字に ◌ があり、tools/tolerances.tsv に書くとほかのファミリーの ◌ にも当たるので、行は tools/tolerances-myanmar.tsv に分けて、ここでだけつなぐ
    Myanmar) cat $F/tolerances.tsv $F/tolerances-myanmar.tsv > $O/tolerances-myanmar.tsv
             TOL=$O/tolerances-myanmar.tsv alphabet $1 --hollow-open=15 --rings=1 --rings-hollowed ;;
    # クメール文字 (12-11 のあなたの「b で進めてください」= 試作 B): ង と太陰暦の記号 2 つの小さな塗りの点を、グジャラートと同じ引数でくり抜く (5 字形が変わる)
    Khmer) alphabet $1 --hollow-open=15 --rings=1 --rings-hollowed ;;
    # デーヴァナーガリー (12-11 のあなたの「2: a」= 見直しの試作 B): 線の端や付け根の塗りの玉を、グジャラートと同じ引数でくり抜く (म が प と同じ形にならないように)。
    # 元の字の ꠳ ꠴ ꠵ はほかのファミリーにもある字なので、行は tools/tolerances-devanagari.tsv に分けて、ここでだけつなぐ (ミャンマーと同じ)
    Devanagari) cat $F/tolerances.tsv $F/tolerances-devanagari.tsv > $O/tolerances-devanagari.tsv
                TOL=$O/tolerances-devanagari.tsv alphabet $1 --hollow-open=15 --rings=1 --rings-hollowed ;;
    # ベンガル文字 (12-11 のあなたの「a で進めて」= ベンガルの玉の試作 B): 線の端や付け根の塗りの玉を、グジャラートと同じ引数でくり抜く。
    # 元の字に ◌ (ক্ষ などの結合の形が ◌ から届く) があり、ほかのファミリーにもある字なので、行は tools/tolerances-bengali.tsv に分けて、ここでだけつなぐ
    Bengali) cat $F/tolerances.tsv $F/tolerances-bengali.tsv > $O/tolerances-bengali.tsv
             TOL=$O/tolerances-bengali.tsv alphabet $1 --hollow-open=15 --rings=1 --rings-hollowed ;;
    *) alphabet $1 ;;
  esac
}
# 地域ごとのファミリー (12-09 のあなたの「1: c」「Noto の分け方を踏襲したいです」): <地域>.txt = Noto Sans <地域> Thin の字 (KR はハングルを除く)・
# <地域>vert.txt = 縦書きの、cmap にない縦の字形 (縦組み用のかな・右上に寄せた小書きのかな・回した ー 〜 など。charsets.py が
# <地域>vert-glyphs.txt に書く) を字形の番号で (--glyphs)。許容は元の字のもの
region() {
  r=$(echo $1 | tr A-Z a-z)
  run $N/NotoSans$1-Thin.otf $O/$r-chars.txt 6 $O/$r.txt $F/tolerances.tsv --rethin
  run $N/NotoSans$1-Thin.otf $O/${r}vert-glyphs.txt 6 $O/${r}vert.txt $F/tolerances.tsv --rethin --glyphs
  if [ $1 = KR ]; then
    # KR のファミリーのハングル (12-09)。--rings=3: 単純化で面積が 7 割より小さくなった輪 (閉じた線) だけを 3% で引き直す (ㅗ ㅜ に挟まれた小さく平たい ㅇ が
    # 三角形やひし形になるため。12-09 のあなたの「2: a」と閾値の A。5 角形の丸と、線が 2 か所で付く丸 (요 여 など。輪にならない) は 6% のまま)
    run $N/NotoSansKR-Thin.otf $O/hangul-chars.txt 6 $O/hangul.txt $F/tolerances.tsv --rethin --rings=3
  fi
}
# ファミリーを選んだとき: そのファミリーだけの組
if [ $# -gt 0 ]; then
  for A in "$@"; do
    if [[ " $REGIONS " == *" $A "* ]]; then region $A; else script_family $A; fi
  done
  exit 0
fi
# 英字の組だけ、ほかの線とつながらない小さい線 (チルダ・ブレーヴェなどの記号) を 3% に (12-09 のあなたの「1: a」。CJK の ゜ の丸などは変えない)。
# --rethin: 細線化で線が消えた・端が削れた字を、1 画素太らせて細線化し直す (12-09。英字の ⸌ ⸜ など。CJK の組も、あなたの「a」で
# × ※ 矢印などのために当てる)
run $N/NotoSans-Thin.ttf $O/latin-chars.txt 6 $O/latin.txt $F/tolerances.tsv 3 --rethin
# 英字の記号の組 (12-10 から。文字ごとのファミリーにだけ入れる。英字の組と同じ設定)
run $N/NotoSans-Thin.ttf $O/latinshared-chars.txt 6 $O/latinshared.txt $F/tolerances.tsv 3 --rethin
# 字数の少ないアルファベット (12-10 のあなたの「どちらもおすすめの形で進めてください」。5 つのファミリーに共通の組 alphabets.txt)
for A in Hebrew Armenian Georgian Cherokee Ethiopic; do
  alphabet $A
done
cat $O/alpha-{hebrew,armenian,georgian,cherokee,ethiopic}{,-forms}.txt > $O/alphabets.txt
for A in $SCRIPT_FAMILIES; do
  script_family $A
done
for R in $REGIONS; do
  region $R
done
for t in 3 2; do
  run $N/NotoSans-Thin.ttf $O/latin-chars.txt $t $O/latin-$t.txt - --rethin
  run $N/NotoSansJP-Thin.otf $O/kana-chars.txt $t $O/kana-$t.txt - --rethin
done
run $N/NotoSansJP-Thin.otf $O/kana-chars.txt 6 $O/kana.txt - --rethin

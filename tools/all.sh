#!/bin/bash
# 地域ごとのファミリー (JP・KR・SC・TC・HK) と文字ごとのファミリー (Thai・ThaiLooped・Lao・LaoLooped・Bengali・Devanagari・Gujarati・Gurmukhi・Tamil・Telugu・Kannada・Malayalam・Oriya・Sinhala・Myanmar・Khmer・Arabic。12-10 から) で 3 つの太さと可変フォントを
# 組み立て (線端は平ら・角は尖らせる・塗りの字は Noto の字形)、字ごとに検査し、見本を描く。出力は build/
# (中心線は tools/glyphs.sh で、塗りの字の一覧は tools/filled.py で、先に書いておく)
# 使い方: リポジトリのどこからでも bash tools/all.sh [ファミリー …] (既定は 22 とも。Python は PYTHON で変えられる。既定は ~/.venvs/plabo の Python)
set -eo pipefail
cd "$(dirname "$0")/.."
F=tools; N=fonts; B=build; P="${PYTHON:-$HOME/.venvs/plabo/bin/python} -I"
# 文字ごとのファミリー (12-10 から。あなたの「1: a」「2: a」= 日本語より選べるフォントが少ない文字を、文字ごとに別のファミリー (英字 + その文字) で足す、
# と「c で進めてください」= タイ・ラオは輪のない形と輪のある形を別のファミリーに。ベンガル文字・デーヴァナーガリー・グジャラート文字・グルムキー文字・タミル文字は 12-10、テルグ文字・カンナダ文字・マラヤーラム文字・オリヤー文字・シンハラ文字・ミャンマー文字は 12-11 のあなたの「a で進めてください」、クメール文字は「b で進めてください」、アラビア文字は「a で進めてください」。
# tools/alphabets.py の FAMILIES と同じ)
SCRIPT_FAMILIES="Thai ThaiLooped Lao LaoLooped Bengali Devanagari Gujarati Gurmukhi Tamil Telugu Kannada Malayalam Oriya Sinhala Myanmar Khmer Arabic"
is_script() { [[ " $SCRIPT_FAMILIES " == *" $1 "* ]]; }
# ファミリーの組 (12-09 から Noto と同じ分け方。あなたの「1: c」「Noto の分け方を踏襲したいです」)。同じ字は前の組が勝つ。
# alphabets = 字数の少ないアルファベット (12-10 から。5 つのファミリーに共通。あなたの「どちらもおすすめの形で進めてください」)。
# 文字ごとのファミリーは、英字の組・英字の記号の組 (latinshared。CJK のファミリーでは日本語などの側の字形を使う記号)・その文字
sets_of() {
  if is_script $1; then
    a=$(echo $1 | tr A-Z a-z); echo latin,latinshared,alpha-$a,alpha-$a-forms; return
  fi
  case $1 in
    JP) echo latin,alphabets,jp,jpvert ;;
    KR) echo latin,alphabets,hangul,kr,krvert ;;
    *) r=$(echo $1 | tr A-Z a-z); echo latin,alphabets,$r,${r}vert ;;
  esac
}
# 字数の少ないアルファベットの元のフォント (GSUB・GPOS を全部引き継ぐ。前のフォントの字が勝つ。tools/alphabets.py の NAMES と同じ順)
AL=$N/NotoSansHebrew-Thin.ttf,$N/NotoSansArmenian-Thin.ttf,$N/NotoSansGeorgian-Thin.ttf,$N/NotoSansCherokee-Thin.ttf,$N/NotoSansEthiopic-Thin.ttf
family() {
  R=$1; r=$(echo $R | tr A-Z a-z); SETS=$(sets_of $R); S=PlaboLineDraft$R
  if is_script $R; then
    # 文字ごとのファミリー: その文字の GSUB・GPOS を全部引き継ぐ (--alphabets)・行の高さは Noto Sans とその文字の Thin から (--metrics)・
    # 縦書きと CJK の塗りの字はない。英字の記号の組の塗りの字は、英字の組と同じく Noto Sans の可変フォントから (noto-glyphs-latinshared.txt)
    L=$F/noto-glyphs-latinshared.txt
    $P $F/build_font.py $B --sets $SETS --name $S --family "Plabo Line Draft $(echo $R | sed 's/Looped$/ Looped/')" \
      --noto-latin $N/NotoSans-VF.ttf --noto-latin-list $F/noto-latin-glyphs.txt,$L --latin-layout $N/NotoSans-Thin.ttf \
      --alphabets $N/NotoSans$R-Thin.ttf --metrics $N/NotoSans-Thin.ttf,$N/NotoSans$R-Thin.ttf --variable
    LAYOUT=--alphabets=$R
  else
    L=$F/noto-glyphs-$r.txt
    # 縦書き (vhea・vmtx・vert・vrt2・BASE) は、そのファミリーの元のフォントから
    $P $F/build_font.py $B --sets $SETS --name $S --family "Plabo Line Draft $R" --noto $N/NotoSans$R-VF.ttf --noto-list $L \
      --noto-latin $N/NotoSans-VF.ttf --latin-layout $N/NotoSans-Thin.ttf --alphabets $AL --vertical $N/NotoSans$R-Thin.otf --variable
    LAYOUT=
  fi
  C="--sets=$SETS --noto-list=$L"
  $P $F/verify_font.py $B $S-Light.ttf 30 $C
  $P $F/verify_font.py $B $S-Regular.ttf 60 $C
  $P $F/verify_font.py $B $S-Bold.ttf 100 $C
  # 可変フォント: 間の太さの点が型どおりか (点ごとのずれ)、と、間の太さを切り出して重なりを除いたものの検査
  $P $F/check_variable.py $B "$S[wght].ttf" 350 550 $C
  $P $F/instance_font.py "$B/$S[wght].ttf" 350 $B/Instance$R-350.ttf
  $P $F/instance_font.py "$B/$S[wght].ttf" 550 $B/Instance$R-550.ttf
  $P $F/verify_font.py $B Instance$R-350.ttf 45 $C
  $P $F/verify_font.py $B Instance$R-550.ttf 80 $C
  # 英字の記号の位置合わせ (mark・mkmk のアンカーが、字のずらし分だけ動いているか)
  $P $F/check_marks.py $B $S-Light.ttf $S-Regular.ttf $S-Bold.ttf Instance$R-350.ttf Instance$R-550.ttf
  # GSUB・GPOS を全部引き継いだ文字 (字数の少ないアルファベット・文字ごとのファミリーの文字) の組み方 (同じ文を元のフォントと HarfBuzz で組んで、
  # 字形の並び・送り・記号の位置を比べる)
  $P $F/check_layout.py $B $S-Light.ttf $S-Regular.ttf $S-Bold.ttf Instance$R-350.ttf Instance$R-550.ttf $LAYOUT
  # ブラウザがウェブフォントを読み込むときの検査 (OTS): TTF・WOFF・WOFF2 で通るか・通したあとも意味が同じか
  $P $F/check_ots.py $B "$S[wght].ttf" $S-Light.ttf $S-Regular.ttf $S-Bold.ttf
  if is_script $R; then
    MODES="overview variable"
  else
    MODES="overview variable vertical"
  fi
  for mode in $MODES; do
    $P $F/specimen.py $B $mode --family=$R
  done
}
for R in ${@:-JP KR SC TC HK $SCRIPT_FAMILIES}; do
  echo "=== $R $(date '+%H:%M')"
  family $R
done
# 線端の比べ (tools/compare-chars.txt の字。JP の組で)・JIS 第 1 水準の漢字と英字と字数の少ないアルファベットの見本 (JP のファミリーで)
if [ $# -eq 0 ] || [[ " $* " == *" JP "* ]]; then
  for caps in round flat flat-miter; do
    $P $F/build_font.py $B --sets latin,jp --only $F/compare-chars.txt --caps $caps --name Caps-$caps --weights Bold
  done
  $P $F/specimen.py $B kanji
  $P $F/specimen.py $B latin
  $P $F/specimen.py $B alphabets
fi
# 文字ごとのファミリーの文字の見本 (元の Thin と 3 つの太さ・全部の字を元の字形に重ねたもの。そろっているファミリーで)
if [ $# -eq 0 ] || [[ " $* " == *" Thai"* ]] || [[ " $* " == *" Lao"* ]] || [[ " $* " == *" Bengali "* ]] || [[ " $* " == *" Devanagari "* ]] || [[ " $* " == *" Gujarati "* ]] || [[ " $* " == *" Gurmukhi "* ]] || [[ " $* " == *" Tamil "* ]] || [[ " $* " == *" Telugu "* ]] || [[ " $* " == *" Kannada "* ]] || [[ " $* " == *" Malayalam "* ]] || [[ " $* " == *" Oriya "* ]] || [[ " $* " == *" Sinhala "* ]] || [[ " $* " == *" Myanmar "* ]] || [[ " $* " == *" Khmer "* ]] || [[ " $* " == *" Arabic "* ]]; then
  $P $F/specimen.py $B scripts
fi
echo "=== done $(date '+%H:%M')"

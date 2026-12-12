# 線の文字のフォント: glyphs.sh が書き出した中心線を、一定の太さに太らせて輪郭にし、TrueType のフォントにする。
# 太さを変えて 4 つのウェイトを作る (重なりを除く)。--variable を付けると、同じ 4 つを型にした可変フォント (重なりを残す) も作る。
# 使い方: python3 -I tools/build_font.py build [--sets latin,jp] [--caps round|flat|flat-miter]
#         [--only <字のファイル>] [--name <ファイル名の頭>] [--family <ファミリー名>] [--weights Light,Regular,Bold] [--noto <Noto Sans JP の可変フォント>] [--variable]
#   --family: ファミリー名 (既定は FAMILY)。地域ごとのファミリー (12-09 から。Noto と同じ分け方) で
#           「smpl JP」「… KR」「… SC」「… TC」「… HK」にする (all.sh)
#   --sets: 読むデータ (build/<名前>.txt。read_set)。latin は英字 (送り幅を太さに合わせて広げる)、latinshared は英字の記号の組 (英字と同じ。
#           12-10 から。文字ごとのファミリーにだけ入れる)、alphabets は字数の少ないアルファベット (英字と同じ。12-10 から)、alpha-<文字>・
#           alpha-<文字>-forms は文字ごとのファミリーの文字 (タイ・ラオ・ベンガル・デーヴァナーガリー・グジャラート・グルムキー・タミル・テルグ・カンナダ・マラヤーラム・オリヤー・シンハラ・ミャンマー・クメール・アラビアなど。英字と同じ。12-10 から。alpha-bengali…・alpha-devanagari…・alpha-gurmukhi… は、横線の端を
#           延ばして隣の字とつなぐ。HEADLINE_SETS)、hangul はハングル (送り幅 920 をどの太さでも
#           変えない。12-09 から)、ほか (jp・kr・sc・tc・hk と縦の字形の <地域>vert) は CJK のフォントから (全角・半角の幅の字は
#           送り幅を変えない)。同じ字は、前に書いたものが勝つ。ファミリーごとの組は all.sh。CJK の組がなければ、著作権の欄に Adobe の表示を入れない
#   --metrics: 行の高さを、渡したフォント (コンマで) の値から決める (12-10 から。文字ごとのファミリーで、Noto Sans Thin とその文字の Thin を渡す)。
#           hhea と sTypo の上は大きいほう・下は深いほう、usWin も大きいほう。渡さなければ CJK の値 (ASCENT・TYPO_ASCENT など)。
#           usWin は、組み立てたあと、固定の 4 つの太さの字の上下の端が収まる値まで上げる (12-12 から。fit_win_metrics)
#   --caps: 線端。flat-miter = 平ら・角は尖らせる (既定。12-08 から)。flat = 平ら・角は丸。round = 丸 (角も丸)。
#           平らにするのは、ほかの線とつながらない端だけで、ほかの線と端が重なる所 (中心線が交わりで分かれた所) は、flat では円で、
#           flat-miter では外側の角を尖らせて埋める (junction_templates)
#   --noto-latin: 同じく、英字の組の塗りの記号 (noto-latin-glyphs.txt) を、Noto Sans の可変フォントから (12-09 から。ウェイトは「l」と「-」で測る)
#   --noto: 中心線では表せない塗りの字 (tools/noto-glyphs-jp.txt) を、Noto Sans JP の可変フォントから、線の太さに合う
#           ウェイトの字形のまま入れる (filled.py が一覧を書く)。--noto-list で一覧のファイルを変えられる (ほかのファミリーは
#           Noto Sans <地域> の可変フォントと noto-glyphs-<地域>.txt)
#   --variable: 可変フォント <名前>[wght].ttf も作る (flat-miter だけ。12-08 から)。軸は wght 100〜700 で、
#           Thin (100。12-11 から)・Light (300)・Regular (400、既定)・Bold (700) の 4 つを型にする。型は <出力>/masters/ に書く
#   --latin-layout: 英字の元のフォント (fonts/NotoSans-Thin.ttf) の GPOS の kern・mark・mkmk と GSUB の ccmp を、英字の組の字の分だけ
#           引き継ぐ (12-09 から)。GDEF も一緒に。英字は太らせた分の送り幅を左右に同じだけ
#           足して字を右にずらすので、kern の値はそのまま、mark・mkmk のアンカーはその字のずらし分だけ右へ動かす (shift_anchors)。
#           可変フォントでは、GPOS・GDEF を型ごとに (ずらし分の違うアンカーで) 入れ、varLib が太さで動くアンカーにする。
#           ccmp は縦書きの vert・vrt2 と 1 つの GSUB にまとめる (merge_layout)。合字のカーソル位置 (GDEF の LigCaretList) も、字のずらし分
#           だけ動かす (12-10 から。それまで動かしていなかった)
#   --alphabets: 字数の少ないアルファベットの元のフォント (fonts/NotoSansHebrew-Thin.ttf,… をコンマで。alphabets.py。12-10 から。
#           文字ごとのファミリーでは、その文字の元のフォント 1 つ)。--sets の alphabets・alpha-<文字>・
#           alpha-<文字>-forms の字 (前のフォントの字が勝つ) と cmap にない字形 (文字のタグ.元の名前) の
#           GSUB・GPOS・GDEF を、feature を絞らずに全部引き継ぎ、--latin-layout のものと 1 つにまとめる (merge_layout・merge_gdef。
#           lookup・記号の組・feature の番号を付け替える)。英字の組と重なる結合文字で、元の字形と位置のずれだけが違うものは、その文字の
#           記号のアンカーをずれの分だけ動かす。字の並びは元のフォントごとの字形の順で (glyph_order)、それでも順の崩れる Coverage
#           (元によって結合文字の順が違う) は、組み立ての最後に並べ直す (sort_coverages)。著作権の欄に、元のフォントの表示を足す
#   --vertical: 縦書き (12-09 から)。ファミリーの元のフォント (fonts/NotoSans<地域>-Thin.otf) から、縦の送りと原点 (vmtx・VORG) で
#           vhea・vmtx を、vert・vrt2 (縦組みで縦の字形に置き換える) で GSUB を、BASE (字面の枠と欧文のベースラインの位置) をそのまま作る。
#           cmap にない縦の字形は、--sets の <地域>vert (glyphs.sh が字形の番号で書き出す。名前は uni3041.vert など) から
#   --base-table: BASE を取る元のフォント (既定は --vertical のフォント。ファミリーごとに元のフォントが違うので、all.sh では使わない)
#
# flat-miter の輪郭 (stroke_templates) は、どの点も「中心線の点 + 太さの半分 × 決まった向き」で、太さに比例して動く。なので、
# 太さの違う型どうしで点の数と並びがそろい、間の太さも型の間を補間してぴったり求まる (可変フォントの型にそのまま使える)。
# 輪郭は、線 1 本ごと (曲がり角の内側が折り返す所では分ける)・分けた所の外側の角・端が重なる所の角の埋め、の重なり合う集まりで、
# 固定の太さのフォントでは Clipper で重なりを除き、可変フォントでは重なりを残す (OVERLAP_SIMPLE の印を付ける)
#
# どのフォントにも (12-12 から。Fontspector の検査から): 名前は Windows の欄だけ (Mac の欄は書かない)・ヒンティングのないフォント向けの gasp と
# prep (add_gasp)・U+00A0 は空白と同じ送り幅 (match_nbsp)・◌ にはどの元のフォントの記号も付ける (main の ring_layout)・◌ の点は中心線から
# 作らず、元の Noto の点の位置に正方形の菱形の枠線を置く (ring_values。元のフォントの隣に可変フォントがあれば、線の太さに合う太さの点の大きさで)。
# 可変フォントの名前付きインスタンスには PostScript 名を付ける
import argparse
import io
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import pathops
import pyclipper
from fontTools import subset, varLib
from fontTools.varLib import instancer
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import otTables, ttProgram
from fontTools.ttLib.tables._g_l_y_f import flagOverlapSimple
from fontTools.ttLib.tables.otBase import BaseTable

sys.path.insert(0, str(Path(__file__).parent))  # python -I では、このディレクトリが読み込みの道にない
import alphabets  # noqa: E402
import vertical  # noqa: E402

DATA_UNITS = 200  # 中心線のデータの目盛り (1 em)
UPM = 1000
SCALE = UPM // DATA_UNITS
FAMILY = "smpl"  # 名前 (12-11 から。Noto・Source・Google を名前に使わない)
# バージョン (名前の欄と head の fontRevision を同じ数から書く。12-11 に 1.000 で公開し、Thin を足して 1.100。
# 12-12 に、固定の Thin・Light の名前・win の値・gasp と prep・◌ の点などを直して 1.200)
FONT_REVISION = 1.2
VERSION = f"Version {FONT_REVISION:.3f}"
# 縦・横のメトリクス (12-09 から。Noto Sans JP と同じ値): 行の高さは hhea と usWinAscent・usWinDescent の 1160 + 288 = 1.448 em
# (前は仮の 1100 + 300)。sTypoAscender・sTypoDescender は字面の枠 (ideographic em-box) にする (OS/2 の仕様: 縦組みもする CJK の
# フォントは em-box の上下にしないと、縦組みが崩れる)。USE_TYPO_METRICS は付けない (付けると、行の高さが em-box の 1 em になる)。
# win は墨の外接箱より小さい (〱 〲 の縦 2 em の字や下に付く結合文字は、古い Windows の描き方 (GDI) で切れる。Noto Sans JP も同じ)
ASCENT, DESCENT = 1160, -288  # hhea
WIN_ASCENT, WIN_DESCENT = 1160, 288  # usWinAscent・usWinDescent
TYPO_ASCENT, TYPO_DESCENT = 880, -120  # em-box (BASE の ideo と同じ)
# 文字ごとのファミリー (CJK の組なし。12-10 から) は、--metrics で main がこれらを書き換える (読むのは親のプロセスだけ)
VERT_ORIGIN = 880  # 縦組みの原点の高さ (em-box の上。Noto Sans JP の VORG の既定)。英字の組の字も、これと送り 1 em
VHEA_ASCENT, VHEA_DESCENT = 500, -500  # 縦組みの行の、中心線から左右の幅 (Noto Sans JP と同じ)
# スタイルの名前 → (usWeightClass = 可変フォントの wght の値, 線の太さ (1 em = 1000))
# Thin は 12-11 から (可変フォントの細い端を、Light の 3 分の 1 の太さまで下げる)
WEIGHTS = {"Thin": (100, 10), "Light": (300, 30), "Regular": (400, 60), "Bold": (700, 100)}
DEFAULT_STYLE = "Regular"  # 可変フォントの既定の型
HALF_MAX = max(width for _, width in WEIGHTS.values()) / 2  # 曲がり角の内側が折り返すかを、いちばん太い型の太さの半分で見る
MITER_LIMIT = 2.0  # 尖らせる角の、頂点から先までの長さの上限 (太さの半分の倍数)。超えたら四角く切る (Clipper の JT_MITER と同じ)
THIN_STEM = 26  # 元の Noto Sans Thin の縦線の太さ ('l' の幅)。英字は、線を太らせた分 (太さ - これ) を左右に足す
# 著作権の欄 (元のフォントの表示)。--alphabets を渡すと、main がその元のフォントの表示 (name の 0 番) を後ろに足し、CJK の組があれば
# Adobe の表示を足し、最後に作った人の表示 (OWN_COPYRIGHT) を足す (読むのは親のプロセスだけ)
COPYRIGHTS = ["Copyright 2022 The Noto Project Authors (https://github.com/notofonts/latin-greek-cyrillic)."]
ADOBE_COPYRIGHT = "Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'."
# 作った人の表示 (12-11 から。予約フォント名は足さない)
OWN_COPYRIGHT = "Copyright 2026 geckour."
LICENSE = "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org"
LICENSE_URL = "https://openfontlicense.org"
PRECISION = 8  # Clipper に渡す座標の倍率 (整数で計算するので、細かく)
ARC_TOLERANCE = 0.5  # 丸い所を折れ線で近づけるときの、ずれの上限 (フォントの単位)
NOTDEF = [(True, [(100, 0), (500, 0), (500, 700), (100, 700)])]


PROPORTIONAL_SETS = ("latin", "alphabets", "alpha-")  # 英字と同じ送り幅の決まりの組 (名前の頭)
# 横線で隣の字とつながる文字 (ベンガル文字・デーヴァナーガリー・グルムキー文字。12-10 から): 送り幅は英字と同じく広げ、横線の端のうち字の左右の端に
# 届くもの (元のフォントで隣の字と重なるもの) を、どの太さでも送り幅の外へ元と同じだけ出るまで延ばして、隣の字の横線とつなぐ。
# 組の名前の頭 → (横線の中心線の高さの範囲 (フォントの単位), (左のはみ出し, 右のはみ出し)) (どちらも元の Thin の横線から):
# ベンガル (横線 586〜607・左右に 10 はみ出す)・デーヴァナーガリー (横線 596〜622・左は字の端ちょうど・右に 15 はみ出す)
# 3 つ目は横線の高さ (中心線の多くが乗る高さ)、4 つ目はそろえ方 (all = 帯の中のほぼ水平な線分の点を全部・ends = 延ばす端から続くほぼ水平な線だけ)。
# 端はその高さで水平に延ばす (12-11 から。それまでは端の線分の傾きのまま延ばし、横線の途中の点も 5〜10 単位上下にずれて、横線の高さがガタついていた)
HEADLINES = {"alpha-bengali": ((580, 610), (10, 10), 595, "all"), "alpha-devanagari": ((595, 625), (0, 15), 610, "all"),
             "alpha-gurmukhi": ((595, 625), (7, 7), 610, "all"),  # グルムキー (横線 596〜622・左右に 7 はみ出す)
             "alpha-arabic": ((-10, 25), (0, 14), 5, "ends")}  # アラビア (12-11 から。字と字をつなぐ線 (y −5〜19) の端を延ばす。右に 14 はみ出し、左は端まで。帯に字の下の曲線も入るので、そろえるのは端から続く線だけ)
HEADLINE_SETS = tuple(HEADLINES)  # 組の名前の頭
HEADLINE_NEAR = 40  # 字の端からこの内側までにある端を延ばす (ঙ のように、元でも端まで届かない横線は延ばさない)
HEADLINE_STUB = 5  # 斜めに終わる端 (া শ ে の頭など。元の曲線が縦線へ下りる形) に足す水平の線の長さ (延ばす前)
HEADLINE_ENDS = {}  # 字 → [(端の点, 延ばす向き (x は ±1), 基点のずらし)]。read_set が入れる (読むのは親のプロセスだけ。仕事には ends で渡す)
# 延ばすのは、元の Thin の輪郭が、横線の高さ (帯を上下に HEADLINE_REACH_BAND 広げた所) で、その側の送り幅の端から HEADLINE_REACH の内側までに
# 届く側の端だけ (12-11 から。それまでは字の端から HEADLINE_NEAR の内側の端を
# 全部延ばしていて、元で 11〜25 内側で止まる ꠷ ꠹ ۦ ࢬ ٨.lf にも、元にない延長が付いていた)
HEADLINE_REACH = 5
HEADLINE_REACH_BAND = 20
_HEADLINE_SOURCES = {}  # 文字 (devanagari など) → (元の Thin, 字形の組, cmap)。headline_reach が読む


def read_set(base: Path, name: str):
    """--sets の組 1 つ (base/<名前>.txt) を、組に合った送り幅の決まりで読む: latin…・alphabets・alpha-… は英字、hangul… はハングル (広げない)、
    ほか (jp・kr・sc・tc・hk と縦の字形の <地域>vert) は CJK のフォントの字。横線でつながる文字の組 (HEADLINE_SETS) は、延ばす横線の端を
    HEADLINE_ENDS に入れる (斜めに終わる端に足す水平の線は、字の線の並びに足す)"""
    glyphs = read(base / f"{name}.txt", latin=name.startswith(PROPORTIONAL_SETS), fixed=name.startswith("hangul"))
    for key, (advance, polylines, proportional) in glyphs.items():
        HEADLINE_ENDS.pop(key, None)
        if name.startswith(HEADLINE_SETS) and advance > 0 and proportional:
            polylines, ends = headline_ends(advance, polylines, *next(v for k, v in HEADLINES.items() if name.startswith(k)),
                                            reach=headline_reach(name, key))
            glyphs[key] = (advance, polylines, proportional)
            if ends:
                HEADLINE_ENDS[key] = ends
    return glyphs


def match_nbsp(glyphs):
    """U+00A0 (ノーブレークスペース) の送り幅と太さによる足しを、空白 (英字の組の、Noto Sans の space) にそろえる (12-12 から)。前は、地域の
    ファミリーでは CJK の組の字 (送り幅 220)、文字ごとのファミリーではその文字のフォントの字のままで、11 のファミリーで空白と幅が違い
    (Fontspector の whitespace_widths が FAIL)、元のフォントにないグジャラートにはなかった。元のフォントの U+00A0 は、どれも記号の土台では
    ない (アラビア文字のフォントは空白と同じ字形で、幅も同じ)。組を読んだあとに、main と、データを読む検査の道具 (verify_font・check_variable) が呼ぶ"""
    if 0x20 in glyphs:
        glyphs[0xA0] = glyphs[0x20]


class _Segments(BasePen):
    """輪郭を線分の並びにする (曲線は 16 に分ける)"""
    def __init__(self, glyph_set):
        super().__init__(glyph_set)
        self.segments, self.current, self.start = [], None, None

    def _moveTo(self, p):
        self.current = self.start = p

    def _lineTo(self, p):
        self.segments.append((self.current, p))
        self.current = p

    def _curveToOne(self, a, b, c):
        p0 = self.current
        for i in range(1, 17):
            t = i / 16
            u = 1 - t
            self._lineTo((u ** 3 * p0[0] + 3 * u * u * t * a[0] + 3 * u * t * t * b[0] + t ** 3 * c[0],
                          u ** 3 * p0[1] + 3 * u * u * t * a[1] + 3 * u * t * t * b[1] + t ** 3 * c[1]))

    def _qCurveToOne(self, a, b):
        p0 = self.current
        for i in range(1, 17):
            t = i / 16
            u = 1 - t
            self._lineTo((u * u * p0[0] + 2 * u * t * a[0] + t * t * b[0], u * u * p0[1] + 2 * u * t * a[1] + t * t * b[1]))

    def _closePath(self):
        if self.current != self.start:
            self._lineTo(self.start)

    _endPath = _closePath


def headline_reach(name: str, key) -> set:
    """横線でつながる文字の組 name の字 key の、元の Thin の輪郭が、横線の高さで送り幅の端に届く側 (-1 = 左・1 = 右) (HEADLINE_REACH)。
    元のフォントは組の名前の文字から (fonts/NotoSans<文字>-Thin.ttf)。cmap にない字形 (名前が「文字のタグ.元の名前」) は元の名前で引く"""
    script = name.split("-")[1]
    if script not in _HEADLINE_SOURCES:
        family = next(f for f in alphabets.FAMILIES if f.lower() == script)
        font = TTFont(alphabets.font_path(Path(__file__).resolve().parent.parent / "fonts", family))
        _HEADLINE_SOURCES[script] = (font, font.getGlyphSet(), font.getBestCmap())
    font, glyph_set, cmap = _HEADLINE_SOURCES[script]
    glyph = cmap[key] if isinstance(key, int) else key.split(".", 1)[1]
    (low, high), *_ = next(v for k, v in HEADLINES.items() if name.startswith(k))
    low, high = low - HEADLINE_REACH_BAND, high + HEADLINE_REACH_BAND
    pen = _Segments(glyph_set)
    glyph_set[glyph].draw(pen)
    xs = []
    for (x0, y0), (x1, y1) in pen.segments:
        if y0 == y1:
            if low <= y0 <= high:
                xs += [x0, x1]
            continue
        ta, tb = (low - y0) / (y1 - y0), (high - y0) / (y1 - y0)
        t0, t1 = max(0.0, min(ta, tb)), min(1.0, max(ta, tb))
        if t0 <= t1:
            xs += [x0 + (x1 - x0) * t0, x0 + (x1 - x0) * t1]
    advance = font["hmtx"][glyph][0]
    return ({-1} if xs and min(xs) <= HEADLINE_REACH else set()) | ({1} if xs and advance - max(xs) <= HEADLINE_REACH else set())


def edge_side(p, advance, overlaps) -> int:
    """線の端 p が、延ばす候補になる字の端の近く (HEADLINE_NEAR の内側から、その側のはみ出しまで) にあれば、その側 (-1 = 左・1 = 右。両方なら左)。なければ 0"""
    if -overlaps[0] <= p[0] <= HEADLINE_NEAR:
        return -1
    if advance - HEADLINE_NEAR <= p[0] <= advance + overlaps[1]:
        return 1
    return 0


def level_headline(advance, polylines, heights, overlaps, level, mode, reach=(-1, 1)):
    """横線の点を、決めた高さ (level) にそろえた線の並び (12-11 から): 帯 (heights) の中のほぼ水平な線分 (傾き 0.2 まで) の点 (mode が all なら
    開いた線の全部、ends なら延ばす端から続く分だけ) と、延ばす端 (字の左右の端の近くにある、ほかの線とつながらない線の端) を、y だけ level に
    動かす (同じ点はどの線でも同じだけ動く)"""
    counts = {}
    for _, points in polylines:
        for p in points:
            counts[p] = counts.get(p, 0) + 1
    def flat(p, q):
        return heights[0] <= p[1] <= heights[1] and heights[0] <= q[1] <= heights[1] and p[0] != q[0] and abs(q[1] - p[1]) <= abs(q[0] - p[0]) * 0.2
    def end_near_edge(p):
        return counts[p] == 1 and heights[0] <= p[1] <= heights[1] and edge_side(p, advance, overlaps) in reach
    moved = {}
    for closed, points in polylines:
        if closed or len(points) < 2:
            continue
        if mode == "all":
            for p, q in zip(points, points[1:]):
                if flat(p, q):
                    moved[p], moved[q] = (p[0], level), (q[0], level)
        else:
            for run in (points, points[::-1]):
                if not end_near_edge(run[0]):
                    continue
                for p, q in zip(run, run[1:]):
                    if not flat(p, q):
                        break
                    moved[p], moved[q] = (p[0], level), (q[0], level)
        for p in (points[0], points[-1]):
            if end_near_edge(p):
                moved.setdefault(p, (p[0], level))
    return [(closed, [moved.get(p, p) for p in points]) for closed, points in polylines]


def headline_ends(advance, polylines, heights, overlaps, level=None, mode="all", reach=(-1, 1)):
    """横線でつながる文字の字の、延ばす横線の端: 横線の高さ (heights) で、字の左右の端から HEADLINE_NEAR の内側 (外は、その側のはみ出し
    (overlaps) まで) にある、ほかの線とつながらない線の端。外へ向かう水平に近い端はその向きに延ばし、斜めの端は水平の線 (HEADLINE_STUB) を足して、その先を
    延ばす。返すのは (足した線を含む線の並び, [(端の点, 延ばす向き, 基点のずらし)])。太さの半分 h の型では、端が (基点のずらし + h) × 向き
    だけ動き、送り幅を広げて右へ (h - THIN_STEM / 2) ずらした字の端から、その側のはみ出しだけ外へ出る (extend_ends)"""
    if level is not None:
        polylines = level_headline(advance, polylines, heights, overlaps, level, mode, reach)
    counts = {}
    for _, points in polylines:
        for p in points:
            counts[p] = counts.get(p, 0) + 1
    lines, ends = list(polylines), []
    for closed, points in polylines:
        if closed or len(points) < 2:
            continue
        for p, q in ((points[0], points[1]), (points[-1], points[-2])):
            if counts[p] > 1 or not heights[0] <= p[1] <= heights[1]:
                continue
            side = edge_side(p, advance, overlaps)
            if side not in reach:  # 字の端の近くにない (0) か、元の輪郭がその側の端に届かない (12-11 から)
                continue
            dx, dy = p[0] - q[0], p[1] - q[1]
            if dx * side > 0 and abs(dy) <= abs(dx) * 0.2:
                end, direction = p, (side, 0.0 if level is not None else dy / abs(dx))  # 高さを決めた組は水平に延ばす (12-11 から)
            else:
                end, direction = (p[0] + side * HEADLINE_STUB, p[1]), (side, 0.0)
                lines.append((False, [p, end]))
            outside = end[0] - advance if side > 0 else -end[0]  # 端が字の端より外にある長さ
            ends.append((end, direction, overlaps[0 if side < 0 else 1] - outside - THIN_STEM / 2))
    return lines, ends


def extend_ends(templates, ends, shift=0.0):
    """型の、延ばす端 (ends。端の点を shift だけ右へずらして見る) の平らな端の 2 点を、太さに合わせて延ばす: 基点に ずらし × 向き を足し、
    向きにも 向き を足す (太さの半分 h の型で、端が (ずらし + h) × 向き だけ動く。点の数と並びは変わらないので、可変フォントの型どうしも
    そろう)"""
    if not ends:
        return templates
    moves = {(p[0] + shift, p[1]): (offset, direction) for p, direction, offset in ends}
    result = []
    for template in templates:
        points = []
        for bx, by, vx, vy in template:
            move = moves.get((bx, by))
            if move:
                (offset, (ux, uy)) = move
                bx, by, vx, vy = bx + offset * ux, by + offset * uy, vx + ux, vy + uy
            points.append((bx, by, vx, vy))
        result.append(points)
    return result


def read(path: Path, latin: bool, fixed: bool = False):
    """コードポイント → (送り幅, [(閉じているか, 点の並び)], 送り幅を太さに合わせて広げるか)。単位はフォントの単位 (UPM)。
    cmap にない字形 (縦の字形 (<地域>vert.txt) と字数の少ないアルファベットの置き換え先) は、コードポイントの代わりに名前 (str。どれも
    「.」を含む) で。fixed: どの字も広げない (ハングルの組)"""
    glyphs = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        code, data = line.split("\t")
        advance, lines = data.split("|", 1)
        advance = int(advance) * SCALE
        polylines = []
        for part in filter(None, lines.split(";")):
            closed = part.startswith("@")
            points = [tuple(int(v) * SCALE for v in p.split(",")) for p in part.lstrip("@").split(" ")]
            polylines.append((closed, points))
        # 英字と、日本語のフォントの字のうち全角 (1 em) でも半角 (0.5 em) でもない幅の字 (プロポーショナルの欧文など) は、送り幅を広げる。
        # 幅 0 の字 (結合文字) は広げない (12-09 まで広げていて、前の字との間が空いた)。ハングルの組 (fixed) は、幅 920 でも広げない
        # (韓国語の字は太さで送り幅を変えないのが普通で、かな・漢字も広げていない。12-09 から)
        glyphs[code if "." in code else int(code, 16)] = (advance, polylines,
                                                          advance > 0 and not fixed and (latin or advance not in (UPM, UPM // 2)))
    return glyphs


def ordered(keys):
    """字の並び: コードポイントの順、そのあとに名前で持つ字形 (cmap にない縦の字形) の名前の順"""
    keys = set(keys)
    return sorted(k for k in keys if isinstance(k, int)) + sorted(k for k in keys if isinstance(k, str))


def is_vertical(key) -> bool:
    """名前で持つ縦の字形 (uni3041.vert など) か"""
    return isinstance(key, str) and key.endswith(".vert")


def source_of(key):
    """字のコードポイント。名前で持つ縦の字形は、元の字の。字数の少ないアルファベットの置き換え先 (cher.uni13A0.alt など) は None"""
    if isinstance(key, str):
        return vertical.source_code(key) if is_vertical(key) else None
    return key


def label(key) -> str:
    """報告に書く字の名前"""
    return key if isinstance(key, str) else f"U+{key:04X}{chr(key)}"


def extra_advance(width: float, proportional: bool, advance: float | None = None) -> int:
    """英字などの、線を太らせた分の送り幅の足し (左右に半分ずつ)。太さに比例する (10・30・60・100 → −16・4・34・74)。THIN_STEM より細い線では
    負になり、字間を詰める (12-11 から。前は 0 で止めていたが、太さに対してまっすぐでないと、可変フォントの型の間でずれる)。advance (元の送り幅) を
    渡すと、送り幅が負にならない所 (−advance) で止める (Thin で、元の送り幅が 16 より狭い字形。グルムキーの 2 つとカンナダの 1 つ)"""
    if not proportional:
        return 0
    extra = round(width - THIN_STEM)
    return extra if advance is None else max(extra, -round(advance))


# ---- flat-miter の輪郭の型 (点 = (基点 x, 基点 y, 向き x, 向き y)。太さの半分 h のときの位置は 基点 + h × 向き) ----

def _directions(points, closed):
    """区間ごとの (向き x, 向き y, 長さ)。閉じた線は、最後の点から最初の点への区間も"""
    count = len(points) if closed else len(points) - 1
    result = []
    for i in range(count):
        (x0, y0), (x1, y1) = points[i], points[(i + 1) % len(points)]
        length = math.hypot(x1 - x0, y1 - y0)
        result.append(((x1 - x0) / length, (y1 - y0) / length, length))
    return result


def _outer_corner(v, a, b, side):
    """頂点 v で区間 a から b へ曲がるときの、外側の縁 (side: 1 = 左・-1 = 右) の角の点: 2 本の縁が交わる点 1 つ。
    その点が頂点から遠すぎる (MITER_LIMIT を超える = 120° より急に曲がる) ときは、二等分線に垂直に、頂点から h の所で四角く切った 2 点"""
    dot = a[0] * b[0] + a[1] * b[1]
    oa, ob = (-a[1] * side, a[0] * side), (-b[1] * side, b[0] * side)
    if 1 + dot >= 2 / MITER_LIMIT ** 2:
        k = 1 / (1 + dot)
        return [(v[0], v[1], (oa[0] + ob[0]) * k, (oa[1] + ob[1]) * k)]
    t = math.tan(math.acos(max(-1.0, min(1.0, dot))) / 4)
    return [(v[0], v[1], oa[0] + t * a[0], oa[1] + t * a[1]), (v[0], v[1], ob[0] - t * b[0], ob[1] - t * b[1])]


def _side_corner(v, a, b, side):
    """頂点 v の、side の縁の点。外側なら _outer_corner、内側なら 2 本の縁が交わる点 (頂点より手前に下がる)"""
    cross = a[0] * b[1] - a[1] * b[0]
    if cross * side < 0:  # 右に曲がると左が外側
        return _outer_corner(v, a, b, side)
    k = side / (1 + a[0] * b[0] + a[1] * b[1])
    return [(v[0], v[1], -(a[1] + b[1]) * k, (a[0] + b[0]) * k)]


def _folds(a, b) -> bool:
    """区間 a と b の間の頂点で、いちばん太い型のとき、内側の縁が交わる点が、どちらかの区間の半分より奥へ下がるか
    (下がると、輪郭が折り返して塗りが打ち消し合いうる)。U ターンに近い角も、これに入る"""
    dot = a[0] * b[0] + a[1] * b[1]
    if 1 + dot < 1e-6:
        return True
    cross = a[0] * b[1] - a[1] * b[0]
    return HALF_MAX * abs(cross) / (1 + dot) > 0.5 * min(a[2], b[2])


def _clockwise(template):
    """1 点から広がる小さな形 (角の埋め) を、TrueType の向き (塗る輪郭は時計回り) にそろえる"""
    area = sum(template[k - 1][2] * template[k][3] - template[k][2] * template[k - 1][3] for k in range(len(template)))
    return template[::-1] if area > 0 else template


def _wedge(v, a, b):
    """線を分けた頂点の外側の角の埋め (頂点・片方の縁の端・角の点・もう片方の縁の端)。内側は 2 本の線の本体が重なって埋まる"""
    side = 1 if a[0] * b[1] - a[1] * b[0] < 0 else -1
    start, end = (v[0], v[1], -a[1] * side, a[0] * side), (v[0], v[1], -b[1] * side, b[0] * side)
    return _clockwise([(v[0], v[1], 0.0, 0.0), start, *_outer_corner(v, a, b, side), end])


def _run(points, segments, run):
    """頂点の番号の並び run をたどる、両端が平らな線 1 本の輪郭: 左の縁を前へ、右の縁を後ろへ (時計回り)"""
    first, last = segments[run[0]], segments[run[-2]]
    start, end = points[run[0]], points[run[-1]]
    left, right = [(start[0], start[1], -first[1], first[0])], [(start[0], start[1], first[1], -first[0])]
    for j in range(1, len(run) - 1):
        a, b = segments[run[j - 1]], segments[run[j]]
        left += _side_corner(points[run[j]], a, b, 1)
        right += _side_corner(points[run[j]], a, b, -1)
    left.append((end[0], end[1], -last[1], last[0]))
    right.append((end[0], end[1], last[1], -last[0]))
    return left + right[::-1]


def junction_templates(polylines):
    """つなぎ目の埋め: 端がほかの線と重なる点 (節点) ごとに、そこから出る線の向きを角度の順に並べ、隣り合う 2 本の間が 180° を超える側
    (外側の角) を、2 本の外側の縁が交わる点まで埋める (たこ形: 節点・片方の縁・交わる点・もう片方の縁)。交わる点が太さ (半分の 2 倍) より
    遠い鋭い角は、面取りにする (三角形)。どちらにするかは角度だけで決まる (太さによらない)。180° 以下の側は、線の本体どうしが重なって埋まる"""
    rays = {}
    for closed, points in polylines:
        if not closed:
            for end, toward in ((points[0], points[1]), (points[-1], points[-2])):
                rays.setdefault(end, []).append(toward)
    # 端がほかの線の途中の点に重なるときは、その点から前後に出る 2 本も足す
    for closed, points in polylines:
        inner = range(len(points)) if closed else range(1, len(points) - 1)
        for k in inner:
            if points[k] in rays:
                rays[points[k]] += [points[k - 1], points[(k + 1) % len(points)]]
    templates = []
    for node, targets in rays.items():
        if len(targets) < 2:
            continue  # つながらない端は平らのまま
        directions = []
        for tx, ty in targets:
            dx, dy = tx - node[0], ty - node[1]
            length = math.hypot(dx, dy)
            if length > 0:
                directions.append((math.atan2(dy, dx), dx / length, dy / length))
        directions.sort()
        for i in range(len(directions)):
            ta, ax, ay = directions[i]
            tb, bx, by = directions[(i + 1) % len(directions)]
            gap = (tb - ta) % (2 * math.pi)
            if gap <= math.pi + 1e-6:
                continue
            # 線 a の左の縁と、線 b の右の縁 (どちらも、この隙間に面する縁)
            nax, nay, nbx, nby = -ay, ax, -by, bx
            det = nax * nby - nay * nbx
            if abs(det) < 1e-9:
                continue
            vx, vy = (nby + nay) / det, -(nbx + nax) / det
            shape = [(0.0, 0.0), (nax, nay), (vx, vy), (-nbx, -nby)] if math.hypot(vx, vy) <= 2 else [(0.0, 0.0), (nax, nay), (-nbx, -nby)]
            area = sum(shape[k - 1][0] * shape[k][1] - shape[k][0] * shape[k - 1][1] for k in range(len(shape))) / 2
            if abs(area) < 1e-3:
                continue  # ほぼまっすぐ続く 2 本の間など (太さ 100 でも面積が 2.5 単位² に満たない)
            templates.append(_clockwise([(node[0], node[1], x, y) for x, y in shape]))
    return templates


def stroke_templates(polylines):
    """flat-miter の輪郭の型の並び。線 1 本ごとに、左右の縁を角で交わらせた 1 つの輪郭 (閉じた線は外と内の 2 つ) にする。
    曲がり角の内側が折り返す頂点 (_folds) では線を分け、平らな端どうしの外側の角を _wedge で埋める (Clipper で太らせた形と同じ範囲になる)"""
    templates = []
    for closed, raw in polylines:
        points = [p for k, p in enumerate(raw) if k == 0 or p != raw[k - 1]]
        if closed and len(points) > 1 and points[0] == points[-1]:
            points.pop()
        if len(points) < 2:
            continue
        closed = closed and len(points) > 2
        n = len(points)
        segments = _directions(points, closed)
        joints = range(n) if closed else range(1, n - 1)
        cuts = [k for k in joints if _folds(segments[k - 1], segments[k % len(segments)])]
        if closed and not cuts:
            left = [p for k in range(n) for p in _side_corner(points[k], segments[k - 1], segments[k], 1)]
            right = [p for k in range(n) for p in _side_corner(points[k], segments[k - 1], segments[k], -1)]
            templates += [left, right[::-1]]
            continue
        if closed:
            runs = []
            for i, cut in enumerate(cuts):
                span = (cuts[(i + 1) % len(cuts)] - cut) % n or n
                runs.append([(cut + j) % n for j in range(span + 1)])
        else:
            bounds = [0, *cuts, n - 1]
            runs = [list(range(bounds[i], bounds[i + 1] + 1)) for i in range(len(bounds) - 1)]
        templates += [_run(points, segments, run) for run in runs]
        templates += [_wedge(points[k], segments[k - 1], segments[k % len(segments)]) for k in cuts]
    return templates + junction_templates(polylines)


def evaluate(templates, half: float, shift: float = 0.0):
    """型を太さの半分 half で置いた輪郭 (小数の座標)。shift は英字の左の足し"""
    return [[(bx + shift + half * vx, by + half * vy) for bx, by, vx, vy in template] for template in templates]


def union(contours):
    """重なり合う輪郭の集まりを、重なりを除いた多角形の並びにする (フォントの単位の整数。外側が時計回り)"""
    paths = [[(round(x * PRECISION), round(y * PRECISION)) for x, y in contour] for contour in contours]
    clipper = pyclipper.Pyclipper()
    try:
        clipper.AddPaths(paths, pyclipper.PT_SUBJECT, True)
    except pyclipper.ClipperException:
        return []  # どの輪郭も面積がない
    return _polygons(clipper.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO))


def _polygons(shapes):
    polygons = []
    for polygon in shapes:
        # Clipper の外側は反時計回り (y が上) なので、逆にして TrueType の向き (外側が時計回り) にする
        points = [(round(x / PRECISION), round(y / PRECISION)) for x, y in reversed(polygon)]
        points = [p for k, p in enumerate(points) if p != points[k - 1]]
        if len(points) >= 3:
            polygons.append(points)
    return polygons


def outline(polylines, width: float, caps: str, ends=()):
    """中心線を太さ width で太らせ、重なりを除いた輪郭 (多角形の並び。フォントの単位。外側が時計回り)。
    flat-miter は型 (stroke_templates) から (ends: 延ばす横線の端。extend_ends)。round・flat は Clipper で太らせる (比べる見本のためだけに残している)"""
    if caps == "flat-miter":
        return union(evaluate(extend_ends(stroke_templates(polylines), ends), width / 2))
    offset = pyclipper.PyclipperOffset(miter_limit=MITER_LIMIT, arc_tolerance=ARC_TOLERANCE * PRECISION)
    open_end = pyclipper.ET_OPENROUND if caps == "round" else pyclipper.ET_OPENBUTT
    for closed, points in polylines:
        path = [(x * PRECISION, y * PRECISION) for x, y in points]
        offset.AddPath(path, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDLINE if closed else open_end)
    if caps == "flat":
        # ほかの線と端が重なる所 (つなぎ目) を円で埋める。つながらない端は平らのまま
        for i, (closed, points) in enumerate(polylines):
            if closed:
                continue
            for end in (points[0], points[-1]):
                joined = any(end in other for j, (_, other) in enumerate(polylines) if j != i) or points.count(end) > 1
                if joined:
                    # 1 点だけの線を丸く太らせると、円になる
                    offset.AddPath([(end[0] * PRECISION, end[1] * PRECISION)], pyclipper.JT_ROUND, pyclipper.ET_OPENROUND)
    return _polygons(offset.Execute(width / 2 * PRECISION))


def _ops(polygons):
    value = []
    for polygon in polygons:
        value.append(("moveTo", (polygon[0],)))
        value += [("lineTo", (p,)) for p in polygon[1:]]
        value.append(("closePath", ()))
    return value


def recorded(task):
    """並列の仕事 1 つ: 1 字の輪郭 (重なりを除いたもの) を、ペンの操作の並びにして返す (プロセスをまたいで渡せるように)"""
    polylines, width, caps, shift, ends = task
    if not polylines:
        return []
    moved = [(closed, [(x + shift, y) for x, y in points]) for closed, points in polylines]
    return _ops(outline(moved, width, caps, [((p[0] + shift, p[1]), d, o) for p, d, o in ends]))


def master_recorded(task):
    """並列の仕事 1 つ: 1 字の、可変フォントの型ごとの輪郭 (重なりを残す。点の数と並びは型どうしでそろう)。placements: [(太さの半分, 英字の左の足し)]。
    ends: 延ばす横線の端 (extend_ends)"""
    polylines, placements, ends = task
    templates = extend_ends(stroke_templates(polylines), ends)
    return [_ops([[(round(x), round(y)) for x, y in contour] for contour in evaluate(templates, half, shift)]) for half, shift in placements]


def noto_weight(font, width: float, stems=("丨", "一")) -> float:
    """線の太さ width に合う Noto の可変フォントのウェイト: 縦線 (stems[0]) の幅と横線 (stems[1]) の高さの平均が width になるウェイト
    (100〜900 を二分探索)。Noto Sans JP は「丨」「一」、Noto Sans は「l」「-」"""
    cmap = font.getBestCmap()

    def stem(weight):
        glyphs = font.getGlyphSet(location={"wght": weight})
        sizes = []
        for character, vertical in ((stems[0], True), (stems[1], False)):
            pen = BoundsPen(glyphs)
            glyphs[cmap[ord(character)]].draw(pen)
            x0, y0, x1, y1 = pen.bounds
            sizes.append(x1 - x0 if vertical else y1 - y0)
        return sum(sizes) / 2

    low, high = 100.0, 900.0
    if stem(low) >= width:
        return low
    for _ in range(20):
        middle = (low + high) / 2
        low, high = (middle, high) if stem(middle) < width else (low, middle)
    return round((low + high) / 2)


def noto_glyphs(font, codes, weight, overlaps=False):
    """Noto の字形 (部品を分解したもの): コードポイント → (送り幅, ペンの操作の並び)。縦の字形の名前 (str) なら、元の字の Noto の縦の字形 (vert)。
    overlaps が偽なら重なりを除く (失敗したら、そのまま)。真なら元の輪郭のまま (可変フォントの型。ウェイトが違っても点の並びがそろう)"""
    cmap = font.getBestCmap()
    vert = vertical.substitutions(font)["vert"] if any(isinstance(c, str) for c in codes) else {}
    glyphs = font.getGlyphSet(location={"wght": weight})
    result = {}
    for code in codes:
        name = vert.get(cmap.get(source_of(code))) if isinstance(code, str) else cmap.get(code)
        if name is None:
            continue
        glyph = glyphs[name]
        recording = DecomposingRecordingPen(glyphs)
        glyph.draw(recording)
        value = recording.value
        if not overlaps:
            try:
                path = pathops.Path()
                recording.replay(path.getPen())
                path.simplify(fix_winding=True, keep_starting_points=False, clockwise=True)
                path.convertConicsToQuads(0.25)
                cleaned = DecomposingRecordingPen(glyphs)
                path.draw(Cu2QuPen(cleaned, max_err=1.0, reverse_direction=False))
                value = cleaned.value
            except pathops.PathOpsError:
                pass
        result[code] = (round(glyph.width), value)
    return result


LATIN_FEATURES = ["kern", "mark", "mkmk", "ccmp"]  # 英字の元のフォントから引き継ぐ feature


def latin_layout_source(path, codes) -> bytes:
    """英字の元のフォントを、codes の字と LATIN_FEATURES (と GDEF) だけに絞ったもの (attach_latin_gpos・attach_latin_gsub に渡す)。
    部品の字を引き込まないように、絞る前に輪郭 (glyf) を外す (このフォントの字は部品を持たない)。cmap にない字形 (小型大文字・
    大文字用の記号など) は足さず (layout_closure)、それを指す規則は落ちる"""
    font = TTFont(path)
    for tag in ("glyf", "loca"):
        del font[tag]
    options = subset.Options()
    options.layout_features = LATIN_FEATURES
    options.layout_closure = False
    options.name_IDs = []
    options.notdef_outline = False
    options.glyph_names = True
    options.bidi_closure = False  # 「<」から「>」のような左右反転の相手を足さない (このフォントにない字を指してしまう。12-09)
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes=codes)
    subsetter.subset(font)
    buffer = io.BytesIO()
    font.save(buffer)
    return buffer.getvalue()


def alphabet_layout_source(path, codes, glyphs) -> bytes:
    """字数の少ないアルファベットの元のフォントを、codes の字と glyphs (cmap にない字形の元の名前) と、全部の feature (と GDEF) に絞ったもの"""
    font = alphabets.layout_subset(path, codes, glyphs)
    buffer = io.BytesIO()
    font.save(buffer)
    return buffer.getvalue()


# GSUB・GPOS を引き継ぐ元 1 つは (絞ったフォント (bytes), cmap にない字形の名前の頭 (英字の元は None), 動かす記号のアンカー
# {このフォントでの字の名前: (x, y)})。英字の元を先頭に、字数の少ないアルファベットの元を続けたもの (sources) を渡す


def _renamed_source(source) -> TTFont:
    """引き継ぐ元を、字の名前をこのフォントの名前に付け替えて開いたもの: cmap にある字は glyph_name、ない字形は「頭.元の名前」
    (英字の元は元の名前のまま)。名前の付け替えは、表を読む前に字の並びの名前を替えておく形 (読むときに、字の番号から新しい名前が付く)"""
    data, prefix, _ = source
    layout = TTFont(io.BytesIO(data))
    renamed = {glyph: glyph_name(code) for code, glyph in layout.getBestCmap().items()}
    layout.setGlyphOrder([renamed.get(glyph, glyph if prefix is None or glyph == ".notdef" else f"{prefix}.{glyph}")
                          for glyph in layout.getGlyphOrder()])
    return layout


def combined_layout(sources) -> dict:
    """引き継ぐ元の GDEF・GSUB・GPOS を 1 つにまとめたもの {表の名前: 表}。先頭の元 (英字) に、ほかの元を足していく。
    英字の組と重なる結合文字のアンカーは、足す前に、その元の動かす分だけ動かす"""
    tables = {}
    for source in sources:
        layout = _renamed_source(source)
        for tag in ("GDEF", "GSUB", "GPOS"):
            if tag in layout:
                layout[tag].table.ensureDecompiled(recurse=True)
        if "GPOS" in layout and source[2]:
            move_anchors(layout["GPOS"], source[2])
        set_offset, class_offset = merge_gdef(tables, layout)
        for tag in ("GSUB", "GPOS"):
            if tag not in layout:
                continue
            if tag in tables:
                merge_layout(tables[tag], layout[tag], set_offset, class_offset)
            else:
                _renumber_lookups(layout[tag].table, 0, set_offset, class_offset)
                tables[tag] = layout[tag]
    return tables


def merge_gdef(tables, layout):
    """layout の GDEF を tables の GDEF に足し、layout の lookup が指す (記号の組 (MarkGlyphSetsDef) の番号, 記号の付け方のクラス
    (MarkAttachClassDef) の番号) に足す数を返す。字の分類は足し合わせ (英字の組と重なる結合文字は、どちらも記号)、記号の組と合字の
    カーソル位置は後ろに足す (カーソル位置の並べ直しは attach_latin_gpos)。記号の付け方のクラス (グジャラート文字が使う。12-10 から) は、
    前の元のクラスの最大の番号だけずらして足す (同じ字が 2 つの元のクラスにあれば止める)"""
    if "GDEF" not in layout:
        return 0, 0
    extra = layout["GDEF"].table
    if "GDEF" not in tables:
        tables["GDEF"] = layout["GDEF"]
        return 0, 0
    target = tables["GDEF"].table
    class_offset = 0
    extra_classes = extra.MarkAttachClassDef.classDefs if getattr(extra, "MarkAttachClassDef", None) else {}
    if extra_classes:
        if getattr(target, "MarkAttachClassDef", None) is None:
            target.MarkAttachClassDef = otTables.ClassDef()
            target.MarkAttachClassDef.classDefs = {}
        classes = target.MarkAttachClassDef.classDefs
        class_offset = max(classes.values(), default=0)
        for glyph, number in extra_classes.items():
            if glyph in classes:
                raise SystemExit(f"{glyph} is in the MarkAttachClassDef of two layout sources")
            classes[glyph] = number + class_offset
        if max(classes.values()) > 255:
            raise SystemExit("too many mark attachment classes")
    if extra.GlyphClassDef:
        if target.GlyphClassDef is None:
            target.GlyphClassDef = extra.GlyphClassDef
        else:
            target.GlyphClassDef.classDefs.update(extra.GlyphClassDef.classDefs)
    target_sets = getattr(target, "MarkGlyphSetsDef", None)
    offset = len(target_sets.Coverage) if target_sets else 0
    extra_sets = getattr(extra, "MarkGlyphSetsDef", None)
    if extra_sets and extra_sets.Coverage:
        if target_sets is None:
            target_sets = target.MarkGlyphSetsDef = otTables.MarkGlyphSetsDef()
            target_sets.MarkSetTableFormat, target_sets.Coverage = 1, []
        target_sets.Coverage = list(target_sets.Coverage) + list(extra_sets.Coverage)
        target_sets.MarkSetCount = len(target_sets.Coverage)
        target.Version = max(target.Version, 0x00010002)
    if extra.LigCaretList:
        if target.LigCaretList is None:
            target.LigCaretList = extra.LigCaretList
        else:
            target.LigCaretList.Coverage.glyphs = list(target.LigCaretList.Coverage.glyphs) + list(extra.LigCaretList.Coverage.glyphs)
            target.LigCaretList.LigGlyph = list(target.LigCaretList.LigGlyph) + list(extra.LigCaretList.LigGlyph)
            target.LigCaretList.LigGlyphCount = len(target.LigCaretList.LigGlyph)
    return offset, class_offset


def _lookup_records(obj, offset):
    """文脈の置き換え・位置合わせの中で、ほかの lookup を番号で指す所 (SubstLookupRecord・PosLookupRecord) に offset を足す"""
    if isinstance(obj, list):
        for item in obj:
            _lookup_records(item, offset)
        return
    if not isinstance(obj, BaseTable):
        return
    name = type(obj).__name__
    if name in ("SubstLookupRecord", "PosLookupRecord"):
        obj.LookupListIndex += offset
    elif name not in ("Coverage", "ClassDef", "Anchor", "ValueRecord", "Device"):
        for value in vars(obj).values():
            _lookup_records(value, offset)


def _renumber_lookups(table, lookup_offset, set_offset, class_offset=0):
    """足す側の lookup の、ほかの lookup を指す番号と、記号の組 (UseMarkFilteringSet のときの MarkFilteringSet) と記号の付け方のクラス
    (フラグの上の 8 ビット。MarkAttachmentType) の番号を付け替える"""
    for lookup in table.LookupList.Lookup:
        if lookup.LookupFlag & 0x0010:
            lookup.MarkFilteringSet += set_offset
        if class_offset and lookup.LookupFlag & 0xFF00:
            lookup.LookupFlag = (lookup.LookupFlag & 0x00FF) | (((lookup.LookupFlag >> 8) + class_offset) << 8)
        if lookup_offset:
            for sub in lookup.SubTable:
                _lookup_records(sub, lookup_offset)


def move_anchors(gpos, moves):
    """記号を付ける位置 (mark・mkmk・合字のアンカー) を、字ごとに moves (字の名前 → (右, 上) か (右, 上, 倍率)) だけ動かす。
    倍率があれば、座標に倍率を掛けてから足し、整数に丸める (◌ を、大きさの違うほかの元のフォントの ◌ のアンカーに合わせる。12-12 から)"""
    def move(anchor, glyph):
        if anchor is not None and glyph in moves:
            dx, dy, *rest = moves[glyph]
            if rest:
                anchor.XCoordinate = round(anchor.XCoordinate * rest[0] + dx)
                anchor.YCoordinate = round(anchor.YCoordinate * rest[0] + dy)
                if anchor.Format == 2:  # 輪郭の点を指す形は、点の番号が合わなくなるので座標だけの形にする
                    anchor.Format = 1
                    del anchor.AnchorPoint
                return
            anchor.XCoordinate += dx
            anchor.YCoordinate += dy
    for lookup in gpos.table.LookupList.Lookup:
        for sub in lookup.SubTable:
            sub = getattr(sub, "ExtSubTable", sub)
            if hasattr(sub, "MarkCoverage"):  # 記号を土台・合字に付ける
                for glyph, record in zip(sub.MarkCoverage.glyphs, sub.MarkArray.MarkRecord):
                    move(record.MarkAnchor, glyph)
            if hasattr(sub, "BaseCoverage"):
                for glyph, record in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
                    for anchor in record.BaseAnchor:
                        move(anchor, glyph)
            if hasattr(sub, "LigatureCoverage"):
                for glyph, attach in zip(sub.LigatureCoverage.glyphs, sub.LigatureArray.LigatureAttach):
                    for component in attach.ComponentRecord:
                        for anchor in component.LigatureAnchor:
                            move(anchor, glyph)
            if hasattr(sub, "Mark1Coverage"):  # 記号を記号に付ける
                for glyph, record in zip(sub.Mark1Coverage.glyphs, sub.Mark1Array.MarkRecord):
                    move(record.MarkAnchor, glyph)
                for glyph, record in zip(sub.Mark2Coverage.glyphs, sub.Mark2Array.Mark2Record):
                    for anchor in record.Mark2Anchor:
                        move(anchor, glyph)


def shift_anchors(gpos, shifts):
    """mark・mkmk のアンカーを、その字のずらし分 (shifts: 字の名前 → 右へずらす量) だけ右へ動かす。記号の字 (送り幅 0) はずらさない"""
    move_anchors(gpos, {glyph: (shift, 0) for glyph, shift in shifts.items()})


def shift_carets(gdef, shifts):
    """合字のカーソル位置 (LigCaretList の座標の形) を、その字のずらし分だけ右へ動かす"""
    carets = gdef.table.LigCaretList
    if not carets:
        return
    for glyph, lig in zip(carets.Coverage.glyphs, carets.LigGlyph):
        for caret in lig.CaretValue:
            if caret.Format in (1, 3):
                caret.Coordinate += shifts.get(glyph, 0)


def attach_latin_gpos(font, sources, shifts):
    """引き継ぐ元をまとめた GDEF と GPOS (英字の kern・mark・mkmk と、字数の少ないアルファベットの全部) を、アンカーと合字のカーソル位置を
    shifts だけ動かして font に入れる"""
    tables = combined_layout(sources)
    if "GPOS" in tables:
        shift_anchors(tables["GPOS"], shifts)
    if "GDEF" in tables:
        shift_carets(tables["GDEF"], shifts)
    for tag in ("GDEF", "GPOS"):
        if tag in tables:
            font[tag] = tables[tag]


def attach_latin_gsub(font, sources):
    """引き継ぐ元をまとめた GSUB (英字の ccmp と、字数の少ないアルファベットの全部) を font に入れる (縦書きの vert・vrt2 は、あとで
    attach_vertical が混ぜる)"""
    tables = combined_layout(sources)
    if "GSUB" in tables:
        font["GSUB"] = tables["GSUB"]


NOTO_LISTS = ("noto-glyphs-jp.txt", "noto-latin-glyphs.txt")  # Noto の字形のまま入れる字の一覧 (日本語のファミリー・英字の組)。ほかのファミリーは noto-glyphs-<地域>.txt


def listed(path) -> list:
    """一覧のファイル (1 行 1 字。# で始まる行は飛ばす) のコードポイント"""
    return [ord(line[0]) for line in Path(path).read_text(encoding="utf-8").splitlines() if line and not line.startswith("#")]


def filled_codes(noto_list=None) -> set:
    """Noto の字形のまま入れる字 (日本語の組の一覧 (noto_list を渡せばそれ) と英字の組の一覧の全部)。検査の道具が外すのに使う"""
    here = Path(__file__).parent
    lists = [Path(noto_list) if noto_list else here / NOTO_LISTS[0], here / NOTO_LISTS[1]]
    return {c for path in lists if path.exists() for c in listed(path)}


CHECK_SETS = ("latin", "jp", "jpvert")  # 検査の道具が既定で読む組 (日本語のファミリー。--sets と同じ順。前の組が勝つ)


def check_options(argv):
    """検査の道具 (verify_font.py・check_variable.py) の引数から、--sets=<組,…> (組み立ての --sets と同じ順) と --noto-list=<塗りの字の一覧>
    を取り出す (地域ごとのファミリーで、ファミリーの組と一覧を渡すため。12-09)。(残りの引数, 読む順の組 (後の組が勝つ), 一覧)"""
    sets, noto_list, rest = CHECK_SETS, None, []
    for arg in argv:
        if arg.startswith("--sets="):
            sets = tuple(arg.split("=", 1)[1].split(","))
        elif arg.startswith("--noto-list="):
            noto_list = arg.split("=", 1)[1]
        else:
            rest.append(arg)
    return rest, tuple(reversed(sets)), noto_list


def glyph_order(codes, kerning=None):
    """字の並び。GPOS・GSUB を引き継ぐとき (kerning = 引き継ぐ元の並び) は、引き継ぐ元の字を、元の順に、元ごとの字形の順で .notdef の
    すぐあとに置き (前の元にある字は飛ばす)、ほかの字はコードポイントの順。
    GPOS・GDEF の Coverage は元のフォントの字の番号の小さい順なので、このフォントの番号でもほぼ小さい順のままになる
    (12-09。コードポイントの順のままだと順が崩れ、fontTools が「Coverage is not sorted」と言って範囲の形で書き直していた)。
    英字の組と重なる結合文字は、元によって順が違う (Noto Sans Cherokee) ので、崩れた所は sort_coverages が並べ直す"""
    names = [glyph_name(c) for c in codes]
    if kerning is None:
        return [".notdef"] + names
    present, order, placed = set(names), [], set()
    for source in kerning:
        for glyph in _renamed_source(source).getGlyphOrder():
            if glyph in present and glyph not in placed:
                order.append(glyph)
                placed.add(glyph)
    return [".notdef"] + order + [name for name in names if name not in placed]


# Coverage と、その字の順に並ぶ配列 (属性の道)。ここにない Coverage (クラスで引く形・形 3 の文脈など) は、配列を持たないので、そのまま並べ替える
PARALLEL = {
    "Coverage": [("PairSet",), ("Value",), ("PosRuleSet",), ("ChainPosRuleSet",), ("SubRuleSet",), ("ChainSubRuleSet",),
                 ("EntryExitRecord",), ("Substitute",), ("LigGlyph",), ("AttachPoint",)],
    "MarkCoverage": [("MarkArray", "MarkRecord")],
    "BaseCoverage": [("BaseArray", "BaseRecord")],
    "LigatureCoverage": [("LigatureArray", "LigatureAttach")],
    "Mark1Coverage": [("Mark1Array", "MarkRecord")],
    "Mark2Coverage": [("Mark2Array", "Mark2Record")],
}


def sort_coverages(font):
    """GDEF・GSUB・GPOS の Coverage を、このフォントの字の番号の順に並べ直す (並びのそろった配列も一緒に。カーニングの相手の並び
    (PairValueRecord) も)。順の崩れた Coverage は、fontTools が範囲の形で書き、OTS が「bad start coverage index」で落とすため"""
    gid = font.getReverseGlyphMap()

    def visit(obj):
        if isinstance(obj, list):
            for item in obj:
                visit(item)
            return
        if not isinstance(obj, BaseTable):
            return
        fields = vars(obj)
        if type(obj).__name__ == "Coverage":
            obj.glyphs = sorted(obj.glyphs, key=gid.__getitem__)
            return
        if type(obj).__name__ == "PairSet":
            obj.PairValueRecord = sorted(obj.PairValueRecord, key=lambda record: gid[record.SecondGlyph])
        handled = set()
        for attr, paths in PARALLEL.items():
            coverage = fields.get(attr)
            if type(coverage).__name__ != "Coverage":
                continue
            arrays = []
            for path in paths:
                holder = obj
                for step in path[:-1]:
                    holder = vars(holder).get(step) if holder is not None else None
                values = vars(holder).get(path[-1]) if holder is not None else None
                if isinstance(values, list) and len(values) == len(coverage.glyphs):
                    arrays.append((holder, path[-1], values))
            order = sorted(range(len(coverage.glyphs)), key=lambda i: gid[coverage.glyphs[i]])
            if order != list(range(len(order))):
                coverage.glyphs = [coverage.glyphs[i] for i in order]
                for holder, name, values in arrays:
                    setattr(holder, name, [values[i] for i in order])
            handled.add(attr)
        for attr, value in fields.items():
            if attr not in handled:
                visit(value)

    for tag in ("GDEF", "GSUB", "GPOS"):
        if tag in font:
            visit(font[tag].table)


# {コードポイント: 同じ字形を指す字}: 文字ごとのファミリーの元のフォントで、入れた字と同じ字形を指す字 (12-11 から。alphabets.aliases)
ALIASES = {}


def glyph_name(code) -> str:
    if isinstance(code, str):
        return code  # cmap にない字形 (縦の字形) は、名前で持っている
    if code == 0x20:
        return "space"
    return f"uni{code:04X}" if code <= 0xFFFF else f"u{code:05X}"


def vertical_layout(source: TTFont, keys, latin_codes, base_source: TTFont = None):
    """縦書きの材料: (字の名前 → (縦の送り, 原点の高さ), {feature: {元の字の名前: 縦の字形の名前}}, BASE)。
    縦の送りと原点は、日本語の組の字と縦の字形は元のフォントの vmtx・VORG から、英字の組の字と、元のフォントにない字 (韓国語の組の
    ハングル) は 1 em と VERT_ORIGIN (Noto Sans KR Thin のハングル 11,531 字も、どれもこの値)。
    置き換えは、元の字も縦の字形もこのフォントの日本語の組にあるものだけ (Noto Sans KR の vert・vrt2 にも、ハングルの置き換えはない)。
    BASE は base_source (なければ source) から"""
    vmtx, vorg, cmap = source["vmtx"].metrics, source["VORG"], source.getBestCmap()
    vert = vertical.substitutions(source)["vert"]
    present = set(keys)
    metrics = {}
    for key in present:
        if isinstance(key, str):
            name = vert.get(cmap.get(source_of(key)))
        else:
            name = None if key in latin_codes else cmap.get(key)
        if name is not None:
            metrics[glyph_name(key)] = (vmtx[name][0], vorg.VOriginRecords.get(name, vorg.defaultVertOriginY))
    jp_codes = {k for k in present if isinstance(k, int) and k not in latin_codes}
    substitutions = {tag: {glyph_name(code): glyph_name(target) for code, target in mapping.items() if target in present}
                     for tag, mapping in vertical.pairs(source, jp_codes).items()}
    base = newTable("BASE")
    base.table = (base_source or source)["BASE"].table  # 座標だけで、字の番号を指さない (BaseCoord の形 1)
    return metrics, substitutions, base


# GSUB の vert・vrt2 を付ける文字 (と DFLT。元のフォントと同じ。hang は Noto Sans KR にあるもので、12-09 に足した。言語ごとの JAN は付けない)
SCRIPTS = ("cyrl", "grek", "hang", "hani", "kana", "latn")


def _langsyses(script):
    return [langsys for langsys in [script.DefaultLangSys] + [r.LangSys for r in script.LangSysRecord] if langsys is not None]


def merge_layout(target, extra, set_offset=0, class_offset=0):
    """GSUB・GPOS の表 extra の lookup・feature・script を target に足す。extra の、ほかの lookup を指す番号 (文脈の置き換え・位置合わせ)・
    記号の組の番号 (set_offset を足す。merge_gdef が返す)・feature の番号を付け替える。同じ文字の script (DFLT) には、既定と言語ごとの
    全部の LangSys に extra の既定の feature を足す (extra の言語ごとの LangSys は、新しい script のものだけ扱う)。
    feature と script は名前の順に並べ直す (同じ名前の feature が 2 つになった LangSys では、HarfBuzz は前のものを使う)"""
    t, e = target.table, extra.table
    lookup_offset, feature_offset = len(t.LookupList.Lookup), len(t.FeatureList.FeatureRecord)
    _renumber_lookups(e, lookup_offset, set_offset, class_offset)
    t.LookupList.Lookup = list(t.LookupList.Lookup) + list(e.LookupList.Lookup)
    for record in e.FeatureList.FeatureRecord:
        record.Feature.LookupListIndex = [i + lookup_offset for i in record.Feature.LookupListIndex]
        t.FeatureList.FeatureRecord.append(record)
    scripts = {record.ScriptTag: record for record in t.ScriptList.ScriptRecord}
    for record in e.ScriptList.ScriptRecord:
        for langsys in _langsyses(record.Script):
            langsys.FeatureIndex = [i + feature_offset for i in langsys.FeatureIndex]
            if langsys.ReqFeatureIndex != 0xFFFF:
                langsys.ReqFeatureIndex += feature_offset
        if record.ScriptTag in scripts:
            if record.Script.LangSysRecord:
                raise SystemExit(f"language systems of a shared script ({record.ScriptTag}) are not supported")
            added = list(record.Script.DefaultLangSys.FeatureIndex) if record.Script.DefaultLangSys else []
            for langsys in _langsyses(scripts[record.ScriptTag].Script):
                langsys.FeatureIndex = list(langsys.FeatureIndex) + added
        else:
            t.ScriptList.ScriptRecord.append(record)
    # feature を名前の順に並べ直し、LangSys の番号を付け替える
    order = sorted(range(len(t.FeatureList.FeatureRecord)), key=lambda i: (t.FeatureList.FeatureRecord[i].FeatureTag, i))
    new_index = {old: new for new, old in enumerate(order)}
    t.FeatureList.FeatureRecord = [t.FeatureList.FeatureRecord[i] for i in order]
    t.ScriptList.ScriptRecord.sort(key=lambda r: r.ScriptTag)
    for record in t.ScriptList.ScriptRecord:
        for langsys in [record.Script.DefaultLangSys] + [r.LangSys for r in record.Script.LangSysRecord]:
            if langsys is None:
                continue
            langsys.FeatureIndex = sorted(new_index[i] for i in langsys.FeatureIndex)
            if langsys.ReqFeatureIndex != 0xFFFF:
                langsys.ReqFeatureIndex = new_index[langsys.ReqFeatureIndex]


def attach_vertical(font, layout):
    """vertical_layout の GSUB (vert・vrt2) と BASE を font に入れる。font に GSUB (英字の組の ccmp) があれば、そこに混ぜる"""
    _, substitutions, base = layout
    lines = ["languagesystem DFLT dflt;"] + [f"languagesystem {script} dflt;" for script in SCRIPTS]
    for tag, mapping in substitutions.items():
        if mapping:
            lines += [f"feature {tag} {{"] + [f"    sub {a} by {b};" for a, b in mapping.items()] + [f"}} {tag};"]
    if "GSUB" in font:
        scratch = TTFont()
        scratch.setGlyphOrder(font.getGlyphOrder())
        addOpenTypeFeaturesFromString(scratch, "\n".join(lines), tables=["GSUB"])
        merge_layout(font["GSUB"], scratch["GSUB"])
    else:
        addOpenTypeFeaturesFromString(font, "\n".join(lines), tables=["GSUB"])
    font["BASE"] = base


def set_metrics(fonts):
    """行の高さを、fonts (Noto Sans Thin とその文字の Thin) の値から決める (文字ごとのファミリー。12-10 から): hhea と sTypo は
    上が大きいほう・下が深いほう、usWin も大きいほう。行の間 (lineGap) は 0。読むのは親のプロセスだけ"""
    global ASCENT, DESCENT, WIN_ASCENT, WIN_DESCENT, TYPO_ASCENT, TYPO_DESCENT
    ASCENT, DESCENT = max(f["hhea"].ascent for f in fonts), min(f["hhea"].descent for f in fonts)
    WIN_ASCENT, WIN_DESCENT = max(f["OS/2"].usWinAscent for f in fonts), max(f["OS/2"].usWinDescent for f in fonts)
    TYPO_ASCENT, TYPO_DESCENT = max(f["OS/2"].sTypoAscender for f in fonts), min(f["OS/2"].sTypoDescender for f in fonts)


def fit_win_metrics(base: Path, name: str):
    """文字ごとのファミリーの usWinAscent・usWinDescent を、固定の 4 つの太さの字の上下の端が収まる値まで上げ、固定のフォントと可変フォントに
    書く (12-12 から。--metrics の main が、組み立てたあとに呼ぶ)。set_metrics は元の Noto の Thin の値を取るので、線を太らせた Bold で、
    字が 11〜61 単位はみ出していた (Fontspector の family/win_ascent_and_descent が FAIL。Windows の GDI では、はみ出た所が切れる)。
    地域のファミリーは、元の Noto CJK と同じく字の端より小さいまま (WIN_ASCENT の注)。この回に組んでいない太さも、あるファイルは書き直す"""
    statics = [base / f"{name}-{style}.ttf" for style in WEIGHTS if (base / f"{name}-{style}.ttf").exists()]
    if not statics:
        return
    heads = [TTFont(path, lazy=True)["head"] for path in statics]
    ascent, descent = max([WIN_ASCENT] + [h.yMax for h in heads]), max([WIN_DESCENT] + [-h.yMin for h in heads])
    for path in statics + [p for p in (base / f"{name}[wght].ttf",) if p.exists()]:
        font = TTFont(path, recalcBBoxes=False, recalcTimestamp=False)
        os2 = font["OS/2"]
        if (os2.usWinAscent, os2.usWinDescent) != (ascent, descent):
            os2.usWinAscent, os2.usWinDescent = ascent, descent
            font.save(path)
    print(f"win metrics of {name}: {ascent}/{descent}", flush=True)


DOTTED_CIRCLE = 0x25CC  # ◌ (点線の丸。記号を単独で打ったときに、HarfBuzz などが土台として足す)


def ring(font: TTFont):
    """元のフォントの ◌ の外枠の (中心 x, 中心 y, 高さ)。◌ がなければ None"""
    glyph = font.getBestCmap().get(DOTTED_CIRCLE)
    if glyph is None:
        return None
    pen = BoundsPen(font.getGlyphSet())
    font.getGlyphSet()[glyph].draw(pen)
    if pen.bounds is None:
        return None
    x0, y0, x1, y1 = pen.bounds
    return (x0 + x1) / 2, (y0 + y1) / 2, y1 - y0


# ◌ の点 (12-12 から): 正方形を 45 度回した菱形の枠線。中心は元の Noto の ◌ の点の中心、外側の大きさは中心から角まで = 元の点の直径 × DIAMOND
# (面積が元の丸い点と同じ)、枠線の太さはどの太さでも RING_LINE (枠線の太さを固定し、どの太さでも枠線にする。
# 各太さの線の太さにすると、Light から穴がふさがる)。前は、細線化で消える点を中心線のデータで小さなひし形 (5 単位の目盛りに丸めたもの) にし、
# 線の太さで太らせていたので、点の形と大きさがばらつき、Bold では隣の点とつながった
DIAMOND = math.sqrt(math.pi / 8)
RING_LINE = 10  # ◌ の点の枠線の太さ (Thin の線と同じ。いちばん小さい点 (アラビア・クメールの Thin。外側 19) で穴が 5 残る)


def ring_source(path: str) -> TTFont:
    """元のフォントを ◌ だけに絞ったもの (ring_dots で太さごとに切り出すのを速くするため)"""
    font = TTFont(path)
    options = subset.Options()
    options.layout_features = []
    options.name_IDs = []
    options.notdef_outline = False
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes=[DOTTED_CIRCLE])
    subsetter.subset(font)
    return font


def ring_dots(source: TTFont, weight: float):
    """元のフォント (ring_source) の ◌ の点ごとの (中心 x, 中心 y, 直径)。可変フォントなら weight で切り出す (CJK・アラビア・クメールの Noto は、
    太いほど点が大きい。ほかの Noto の ◌ は太さで変わらない)"""
    font = source
    if "fvar" in font:
        axes = {a.axisTag: a for a in font["fvar"].axes}
        location = {"wght": max(axes["wght"].minValue, min(axes["wght"].maxValue, weight))}
        if "wdth" in axes:
            location["wdth"] = 100
        font = instancer.instantiateVariableFont(font, location, inplace=False)
    glyph_set = font.getGlyphSet()
    recording = DecomposingRecordingPen(glyph_set)
    glyph_set[font.getBestCmap()[DOTTED_CIRCLE]].draw(recording)
    dots, points = [], []
    for operator, operands in recording.value:
        if operator == "moveTo":
            points = list(operands)
        elif operator in ("lineTo", "qCurveTo", "curveTo"):
            points.extend(operands)
        elif operator in ("closePath", "endPath") and points:
            xs, ys = [p[0] for p in points], [p[1] for p in points]
            dots.append(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, (max(xs) - min(xs) + max(ys) - min(ys)) / 2))
            points = []
    return dots


def ring_values(dots, shift: int):
    """◌ のペンの操作の並び: 点ごとに、整数の中心の正方形の菱形の枠線 (外側は時計回り、穴は反時計回り)。外側の大きさ (中心から角まで) は、
    輪の点の直径の平均から決めた 1 つの整数で、どの点も同じ (元の Noto の点は、直径が点ごとに 1 単位ほど違う)。穴は、外側から枠線の太さ
    RING_LINE の √2 倍 (角までの長さで) 小さい整数。shift: 英字と同じく右へずらす量 (太らせた分の送り幅の半分)"""
    outer = round(sum(d for _, _, d in dots) / len(dots) * DIAMOND)
    inner = outer - round(RING_LINE * math.sqrt(2))
    if inner < 1:
        raise SystemExit(f"the dots of the dotted circle are too small for an outline ({outer})")
    values = []
    for cx, cy, _ in dots:
        x, y = round(cx) + shift, round(cy)
        values += [("moveTo", ((x, y + outer),)), ("lineTo", ((x + outer, y),)), ("lineTo", ((x, y - outer),)), ("lineTo", ((x - outer, y),)), ("closePath", ()),
                   ("moveTo", ((x, y + inner),)), ("lineTo", ((x - inner, y),)), ("lineTo", ((x, y - inner),)), ("lineTo", ((x + inner, y),)), ("closePath", ())]
    return values


def ring_move(source, target):
    """元のフォントの ◌ (source = ring) に付くアンカーを、このフォントの ◌ の元の字形 (target = ring) に合わせる動かし方 (右, 上, 倍率)
    (move_anchors に渡す): 中心からの距離を外枠の高さの比で伸ばし、中心を重ねる"""
    scale = target[2] / source[2]
    return target[0] - source[0] * scale, target[1] - source[1] * scale, scale


def family_name(caps: str) -> str:
    return FAMILY if caps == "flat-miter" else f"{FAMILY} {caps.title().replace('-', ' ')}"


def assemble(codes, values, advances, style: str, family: str, out: Path, overlaps=False, kerning=None, attach=True, layout=None, shifts=None):
    """ペンの操作の並びと送り幅から、TrueType のフォントを書く。overlaps: 可変フォントの型 (閉じる点を落とさず、点の並びを保つ)。
    kerning: GSUB・GPOS を引き継ぐ元の並び (main。字の並びを決め、まとめた GPOS・GDEF をアンカーを shifts だけ動かして入れ、attach なら
    GSUB も入れる)。
    layout: vertical_layout の結果 (vhea・vmtx を作り、attach なら GSUB・BASE も入れる)。可変フォントの型は attach を偽にし、GSUB・BASE は
    組み立てたあとに入れる"""
    weight_class = WEIGHTS[style][0]
    names = {c: glyph_name(c) for c in codes}
    order = glyph_order(codes, kerning)
    glyf = {}
    for name in order:
        pen = TTGlyphPen(None, outputImpliedClosingLine=overlaps)
        for operator, operands in values[name]:
            getattr(pen, operator)(*operands)
        glyf[name] = pen.glyph()
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    # 元のフォントで同じ字形を指す字 (アラビア文字の表示用の独立形など。ALIASES。12-11 から) も、同じ字形を指す
    fb.setupCharacterMap({**{c: names[c] for c in codes if isinstance(c, int)}, **{a: glyph_name(c) for a, c in ALIASES.items() if c in names}})
    fb.setupGlyf(glyf)
    glyf_table = fb.font["glyf"]
    metrics = {}
    for name in order:
        g = glyf_table[name]
        g.recalcBounds(glyf_table)
        metrics[name] = (advances[name], getattr(g, "xMin", 0))
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ASCENT, descent=DESCENT, lineGap=0)
    if layout is not None:
        # 縦の送りと、上の余白 (原点の高さ - 字形の上の端)。TrueType では、原点の高さ = 字形の上の端 + 上の余白。輪郭のない字は 0 + 原点の高さ
        vertical_metrics = {}
        for name in order:
            advance, origin = layout[0].get(name, (UPM, VERT_ORIGIN))
            vertical_metrics[name] = (advance, origin - getattr(glyf_table[name], "yMax", 0))
        fb.setupVerticalMetrics(vertical_metrics)
        fb.setupVerticalHeader(ascent=VHEA_ASCENT, descent=VHEA_DESCENT, lineGap=0)
    # Regular・Bold 以外 (Thin・Light) は、ファミリー名に太さを入れ、スタイルを Regular にする (Noto Sans Thin と同じ書き方。12-12 から)。
    # 前はファミリー名が Regular と同じで、Windows の GDI が Thin・Light・Regular を同じ「smpl JP」の Regular として数え、取り違えた
    ribbi = style in ("Regular", "Bold")
    # Mac の名前 (platform 1) は書かない (12-12 から。元の Noto Sans にもない。前は fontTools の既定で Windows と Mac の両方に書いていた)
    fb.setupNameTable({
        "copyright": " ".join(COPYRIGHTS),
        "familyName": family if ribbi else f"{family} {style}",
        "styleName": style if ribbi else "Regular",
        "uniqueFontIdentifier": f"{VERSION};{family.replace(' ', '')}-{style}",
        "fullName": f"{family} {style}",
        "version": VERSION,
        "psName": f"{family.replace(' ', '')}-{style}",
        "licenseDescription": LICENSE,
        "licenseInfoURL": LICENSE_URL,
        "typographicFamily": family,
        "typographicSubfamily": style,
    }, mac=False)
    # Bold のほかは、名前の欄のスタイルが Regular なので、REGULAR の印 (1 << 6) を付ける (Noto Sans Thin と同じ。12-12 から。前は Thin・Light が 0)。
    # USE_TYPO_METRICS (1 << 7) は付けない
    selection = (1 << 5) if style == "Bold" else (1 << 6)
    # fsType は 0 (埋め込みの制限なし。元の Noto と同じ。12-11 から。前は指定せず、fontTools の既定の 4 = プレビューと印刷のみ だった)
    fb.setupOS2(
        version=4, usWeightClass=weight_class, fsSelection=selection, achVendID="NONE", fsType=0,
        sTypoAscender=TYPO_ASCENT, sTypoDescender=TYPO_DESCENT, sTypoLineGap=0,
        usWinAscent=WIN_ASCENT, usWinDescent=WIN_DESCENT,
        sxHeight=536, sCapHeight=714,  # Noto Sans の x の高さと大文字の高さ
    )
    fb.font["OS/2"].recalcUnicodeRanges(fb.font)
    # 文字コードの欄 (ulCodePageRange。12-11 から。前は 0 = どの文字コードの字も持たないことになっていた) を、字の割り当てから求める
    fb.font["OS/2"].recalcCodePageRanges(fb.font)
    fb.font["head"].fontRevision = FONT_REVISION
    fb.setupPost()
    fb.font["head"].macStyle = 1 if style == "Bold" else 0
    if kerning is not None:
        attach_latin_gpos(fb.font, kerning, shifts or {})
        if attach:
            attach_latin_gsub(fb.font, kerning)
    if layout is not None and attach:
        attach_vertical(fb.font, layout)
    sort_coverages(fb.font)
    add_gasp(fb.font)
    fb.save(out)
    return out


def add_gasp(font):
    """ヒンティングのないフォント向けの gasp と prep (12-12 から。gftools fix-nonhinting と同じ中身): どの大きさでもなめらかに描き
    (gasp 0x000F)、ドロップアウト制御を入れる (prep。細い線が小さい字で消えないように)。prep が 1 つ積むので、maxp のスタックの数を 1 以上にする"""
    gasp = newTable("gasp")
    gasp.version = 1
    gasp.gaspRange = {0xFFFF: 0x000F}
    program = ttProgram.Program()
    program.fromAssembly(["PUSHW[]", "511", "SCANCTRL[]", "PUSHB[]", "4", "SCANTYPE[]"])
    prep = newTable("prep")
    prep.program = program
    font["gasp"] = gasp
    font["prep"] = prep
    font["maxp"].maxStackElements = max(font["maxp"].maxStackElements, 1)


def build(glyphs, style: str, caps: str, out: Path, pool, noto=None, kerning=None, layout=None, ring=None):
    """固定の太さのフォント 1 つ (重なりを除く)。noto: Noto の字形のまま入れる字 (コードポイント → (送り幅, ペンの操作の並び))。
    ring: ◌ の点 (スタイル → ring_dots)。あれば、◌ は中心線から作らず、菱形の点にする"""
    noto = noto or {}
    width = WEIGHTS[style][1]
    codes = ordered(set(glyphs) | set(noto))
    lines = [c for c in codes if c not in noto]
    extras = {c: extra_advance(width, glyphs[c][2], glyphs[c][0]) for c in lines}
    tasks = [(NOTDEF, width, caps, 0, ())] + [(glyphs[c][1], width, caps, extras[c] // 2, HEADLINE_ENDS.get(c, ())) for c in lines]
    results = pool.map(recorded, tasks, chunksize=64)
    if ring and DOTTED_CIRCLE in lines:
        results[1 + lines.index(DOTTED_CIRCLE)] = ring_values(ring[style], extras[DOTTED_CIRCLE] // 2)
    values = {".notdef": results[0], **{glyph_name(c): v for c, v in zip(lines, results[1:])}, **{glyph_name(c): noto[c][1] for c in noto}}
    advances = {".notdef": 600, **{glyph_name(c): glyphs[c][0] + extras[c] for c in lines}, **{glyph_name(c): noto[c][0] for c in noto}}
    shifts = {glyph_name(c): extras[c] // 2 for c in lines if extras[c]}
    return assemble(codes, values, advances, style, family_name(caps), out, kerning=kerning, layout=layout, shifts=shifts)


def build_variable(glyphs, out: Path, masters_dir: Path, pool, notos, kerning=None, layout=None, ring=None):
    """可変フォント (軸 wght。WEIGHTS の 4 つを型にし、DEFAULT_STYLE が既定)。notos: スタイルごとの Noto の字形 (重なりを残したもの)。
    ring: build と同じ (型ごとの菱形の点は、点の数と並びが同じなので、そのまま補間できる)"""
    styles = list(WEIGHTS)
    codes = ordered(set(glyphs) | set(notos[0]))
    lines = [c for c in codes if c not in notos[0]]
    placements = lambda proportional, advance: [(WEIGHTS[s][1] / 2, extra_advance(WEIGHTS[s][1], proportional, advance) // 2) for s in styles]  # noqa: E731
    tasks = [(NOTDEF, placements(False, None), ())] + [(glyphs[c][1], placements(glyphs[c][2], glyphs[c][0]), HEADLINE_ENDS.get(c, ())) for c in lines]
    results = pool.map(master_recorded, tasks, chunksize=64)
    if ring and DOTTED_CIRCLE in lines:
        advance, _, proportional = glyphs[DOTTED_CIRCLE]
        results[1 + lines.index(DOTTED_CIRCLE)] = [ring_values(ring[s], extra_advance(WEIGHTS[s][1], proportional, advance) // 2) for s in styles]
    masters_dir.mkdir(parents=True, exist_ok=True)
    document = DesignSpaceDocument()
    document.addAxisDescriptor(name="Weight", tag="wght", minimum=min(w for w, _ in WEIGHTS.values()),
                               default=WEIGHTS[DEFAULT_STYLE][0], maximum=max(w for w, _ in WEIGHTS.values()))
    for i, style in enumerate(styles):
        noto = notos[i]
        values = {".notdef": results[0][i], **{glyph_name(c): r[i] for c, r in zip(lines, results[1:])}, **{glyph_name(c): noto[c][1] for c in noto}}
        advances = {".notdef": 600, **{glyph_name(c): glyphs[c][0] + extra_advance(WEIGHTS[style][1], glyphs[c][2], glyphs[c][0]) for c in lines},
                    **{glyph_name(c): noto[c][0] for c in noto}}
        shifts = {glyph_name(c): extra_advance(WEIGHTS[style][1], glyphs[c][2], glyphs[c][0]) // 2 for c in lines if glyphs[c][2]}
        path = assemble(codes, values, advances, style, FAMILY, masters_dir / f"{out.stem.split('[')[0]}-{style}.ttf", overlaps=True,
                        kerning=kerning, attach=False, layout=layout, shifts=shifts)
        document.addSourceDescriptor(path=str(path), location={"Weight": WEIGHTS[style][0]}, styleName=style, familyName=FAMILY)
        # 名前付きインスタンスに PostScript 名 (固定のフォントと同じ smplJP-Thin など) を付ける (12-12 から。前はなく、Fontspector の
        # fvar_instance_ps_names が FAIL)
        document.addInstanceDescriptor(familyName=FAMILY, styleName=style, location={"Weight": WEIGHTS[style][0]},
                                       postScriptFontName=f"{FAMILY.replace(' ', '')}-{style}")
    font, _, _ = varLib.build(document)
    # 輪郭が重なったままなので、macOS などが重なりを正しく塗るように、輪郭のある字すべてに OVERLAP_SIMPLE の印を付ける
    glyf = font["glyf"]
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        if glyph.numberOfContours > 0:
            glyph.flags[0] |= flagOverlapSimple
    buildStatTable(font, [{"tag": "wght", "name": "Weight", "values": [
        {"value": WEIGHTS[s][0], "name": s, **({"flags": 0x2} if s == DEFAULT_STYLE else {})} for s in styles]}], macNames=False)
    font["name"].setName(FAMILY.replace(" ", ""), 25, 3, 1, 0x409)  # 可変フォントの PostScript 名の頭
    # Mac の名前は書かない (assemble と同じ。varLib が軸・インスタンスの名前を Mac にも足すことがあるので、最後に除く。12-12 から)
    font["name"].names = [record for record in font["name"].names if record.platformID != 1]
    add_gasp(font)  # varLib は既定の型の gasp・prep を引き継ぐが、念のため入れ直す
    if kerning is not None:
        attach_latin_gsub(font, kerning)  # GPOS・GDEF は型ごとに入れて varLib が混ぜた (アンカーが太さで動く)。GSUB は太さで変わらない
    if layout is not None:
        attach_vertical(font, layout)  # 同じく (縦の送りと原点は型ごとの vmtx から、varLib が gvar の点と VVAR にする)
    sort_coverages(font)
    font.save(out)
    return out


def main():
    global FAMILY
    parser = argparse.ArgumentParser()
    parser.add_argument("base")
    parser.add_argument("--sets", default="latin,jp")
    parser.add_argument("--caps", default="flat-miter", choices=["round", "flat", "flat-miter"])
    parser.add_argument("--only")
    parser.add_argument("--name", default="smpl")
    parser.add_argument("--family", help=f"ファミリー名 (既定は {FAMILY}。中国語の地域のファミリーは '{FAMILY} SC' など)")
    parser.add_argument("--weights", default="Thin,Light,Regular,Bold")
    parser.add_argument("--noto", help="Noto Sans JP の可変フォント (fonts/NotoSansJP-VF.ttf)")
    parser.add_argument("--noto-list", default=str(Path(__file__).parent / NOTO_LISTS[0]))
    parser.add_argument("--noto-latin", help="Noto Sans の可変フォント (fonts/NotoSans-VF.ttf)。英字の組の塗りの記号に")
    parser.add_argument("--noto-latin-list", default=str(Path(__file__).parent / NOTO_LISTS[1]))
    parser.add_argument("--variable", action="store_true", help="可変フォント <名前>[wght].ttf も作る (flat-miter だけ)")
    parser.add_argument("--latin-layout", help="kern・mark・mkmk・ccmp を引き継ぐ英字の元のフォント (fonts/NotoSans-Thin.ttf)")
    parser.add_argument("--alphabets", help="GSUB・GPOS を全部引き継ぐ、字数の少ないアルファベットの元のフォント (fonts/NotoSansHebrew-Thin.ttf,… をコンマで。"
                                            "--latin-layout も要る)")
    parser.add_argument("--vertical", help="縦書きの vmtx・GSUB・BASE を引き継ぐ日本語の元のフォント (fonts/NotoSansJP-Thin.otf)")
    parser.add_argument("--base-table", help="BASE を取る元のフォント (既定は --vertical のもの。韓国語の組を入れるときは fonts/NotoSansKR-Thin.otf)")
    parser.add_argument("--metrics", help="行の高さを決めるフォント (fonts/NotoSans-Thin.ttf,fonts/NotoSansThai-Thin.ttf のようにコンマで。文字ごとのファミリー)")
    args = parser.parse_args()
    if args.family:
        FAMILY = args.family  # 読むのは親のプロセスだけ (名前のテーブル・可変フォントの型)。multiprocessing の子は読まない
    if args.metrics:
        set_metrics([TTFont(path, lazy=True) for path in args.metrics.split(",")])
    base = Path(args.base)
    # latin_codes: 縦書きで英字と同じに扱う字 (英字の組と字数の少ないアルファベットの組)。english_codes: 英字の組の字 (英字の元のフォントの
    # 規則を引き継ぐ相手)。alphabet_keys: 字数の少ないアルファベットの組の字と、cmap にない字形の名前
    # origin: 字ごとに、どの組から入ったか (◌ の字形の元のフォントを決めるため。12-12 から)
    glyphs, latin_codes, english_codes, alphabet_keys, origin = {}, set(), set(), set(), {}
    for name in reversed(args.sets.split(",")):
        data = read_set(base, name)
        glyphs.update(data)
        origin.update(dict.fromkeys(data, name))
        if name.startswith(PROPORTIONAL_SETS):
            latin_codes |= set(data)
        if name.startswith("latin"):
            english_codes |= set(data)
        if name == "alphabets" or name.startswith("alpha-"):
            alphabet_keys |= set(data)
    match_nbsp(glyphs)
    wanted = None
    if args.only:
        wanted = {ord(c) for c in Path(args.only).read_text(encoding="utf-8") if c not in "\r\n"}
        glyphs = {c: g for c, g in glyphs.items() if c in wanted}
    # Noto の字形のまま入れる字の元: (名前, 可変フォント, コードポイント, ウェイトを測る縦線と横線)。CJK の組は Noto Sans <地域>、英字の組は Noto Sans。
    # 名前は報告に書くもので、可変フォントのファミリー名から
    sources = []
    for name, path, list_path, stems in (("Noto Sans CJK", args.noto, args.noto_list, ("丨", "一")),
                                          ("Noto Sans", args.noto_latin, args.noto_latin_list, ("l", "-"))):
        if path:
            name = TTFont(path, lazy=True)["name"].getDebugName(16) or TTFont(path, lazy=True)["name"].getDebugName(1) or name
            codes = [c for one in list_path.split(",") for c in listed(one)]  # 一覧はコンマで複数渡せる (文字ごとのファミリーの英字の記号の組)
            if wanted is not None:
                codes = [c for c in codes if c in wanted]
            # その字の縦の字形 (cmap にない字形) も、Noto の縦の字形のまま
            codes += [k for k in glyphs if isinstance(k, str) and source_of(k) in set(codes)]
            sources.append((name, TTFont(path), codes, stems))
    noto_codes = [c for _, _, codes, _ in sources for c in codes]
    weights = [{style: noto_weight(font, WEIGHTS[style][1], stems) for style in WEIGHTS} for _, font, _, stems in sources]

    def notos_for(style, overlaps=False):
        merged = {}
        for (_, font, codes, _), weight in zip(sources, weights):
            merged.update(noto_glyphs(font, codes, weight[style], overlaps=overlaps))
        return merged

    kerning, kern_note = None, ""
    # ◌ (12-12 から): 字形は 1 つの元のフォント (地域のファミリーは CJK の組、文字ごとのファミリーはその文字のフォント) のものだが、
    # 英字・字数の少ないアルファベット・文字のフォントの ◌ も、それぞれの記号を付ける土台になっている。前はその字形の元のフォントの記号しか
    # 付かず、英字・キリル文字などの結合文字 268〜323 個が ◌ に付かなかった (Fontspector の dotted_circle が FAIL)。なので、どの元のフォントの
    # 位置合わせにも ◌ を入れ、アンカーを、このフォントの ◌ の元の字形の大きさと位置に合わせて動かす (ring_move)
    ring_path = None
    if DOTTED_CIRCLE in glyphs:
        set_name = origin[DOTTED_CIRCLE]
        if set_name.startswith("latin"):
            ring_path = args.latin_layout
        elif set_name.startswith("alpha") and args.alphabets:
            ring_path = next((p for p in args.alphabets.split(",") if DOTTED_CIRCLE in TTFont(p, lazy=True).getBestCmap()), None)
        elif args.vertical:
            ring_path = args.vertical  # CJK の組の字は、縦書きを引き継ぐ元のフォント (Noto Sans <地域> Thin) から
    ring_target = ring(TTFont(ring_path)) if ring_path and args.latin_layout else None
    # ◌ の点 (DIAMOND の注): 元のフォントの隣に可変フォント (NotoSansJP-Thin.otf なら NotoSansJP-VF.ttf) があれば、それを、塗りの字と
    # 同じく線の太さに合う太さ (先頭の元 = CJK のファミリーは Noto Sans <地域>、文字ごとのファミリーは Noto Sans の太さ) で切り出す
    ring_geometry = None
    if ring_path:
        variable = Path(ring_path).with_name(Path(ring_path).name.rsplit("-", 1)[0] + "-VF.ttf")
        source_path = variable if variable.exists() else Path(ring_path)
        source = ring_source(str(source_path))
        ring_geometry = {style: ring_dots(source, weights[0][style] if weights else WEIGHTS[style][0]) for style in WEIGHTS}
        print(f"dotted circle from {source_path.name}: " + ", ".join(
            f"{style} {len(dots)} dots outer {round(sum(d for _, _, d in dots) / len(dots) * DIAMOND)}" for style, dots in ring_geometry.items()), flush=True)

    def ring_layout(path, codes):
        """元のフォント path の位置合わせを引き継ぐ字に ◌ を足したものと、◌ のアンカーの動かし方 ({字の名前: (右, 上, 倍率)})"""
        source = ring(TTFont(path, lazy=True)) if ring_target else None
        if source is None or DOTTED_CIRCLE in codes:
            return codes, {}
        return sorted(set(codes) | {DOTTED_CIRCLE}), ({} if path == ring_path else {glyph_name(DOTTED_CIRCLE): ring_move(source, ring_target)})

    if args.latin_layout:
        # 英字の組から入れた字 (Noto の字形のまま入れる字は除く) だけを、カーニング・記号の位置合わせの相手にする
        kern_codes = sorted(c for c in english_codes if c in glyphs and c not in set(noto_codes))
        latin_codes_with_ring, latin_moves = ring_layout(args.latin_layout, kern_codes)
        kerning = [(latin_layout_source(args.latin_layout, latin_codes_with_ring), None, latin_moves)]
        kern_note = f", {'/'.join(LATIN_FEATURES)} for {len(kern_codes)} characters"
        if args.alphabets:
            # 字数の少ないアルファベット: 元のフォントごとに、その字 (前の元にある字は除く)・英字の組と重なる結合文字 (位置のずれだけ違うもの)・
            # cmap にない字形の、全部の feature を引き継ぐ
            reference, taken, notes = TTFont(args.latin_layout), set(), []
            alphabet_codes = sorted(c for c in alphabet_keys if isinstance(c, int) and c in glyphs)
            for path in args.alphabets.split(","):
                font = TTFont(path)
                tag, prefix, cmap = alphabets.script_tag(font), alphabets.glyph_prefix(font), font.getBestCmap()
                codes = [c for c in alphabet_codes if c in cmap and c not in taken]
                taken |= set(codes)
                shared = alphabets.shared_marks(font, reference, kern_codes)
                forms = sorted(k[len(prefix) + 1:] for k in alphabet_keys if isinstance(k, str) and k.startswith(f"{prefix}.") and k in glyphs)
                moves = {glyph_name(c): delta for c, delta in shared.items() if delta != (0, 0)}
                ALIASES.update(alphabets.aliases(cmap, codes, set(glyphs)))  # 読むのは親のプロセスだけ (assemble)
                layout_codes, ring_moves = ring_layout(path, codes + sorted(shared))
                kerning.append((alphabet_layout_source(path, layout_codes, forms), prefix, {**moves, **ring_moves}))
                notes.append(f"{tag} {len(codes)}+{len(forms)}+{len(shared)} marks")
                notice = font["name"].getDebugName(0).rstrip(".") + "."
                if notice not in COPYRIGHTS:
                    COPYRIGHTS.append(notice)  # 読むのは親のプロセスだけ (名前のテーブル)
            kern_note += f", all features of {', '.join(notes)}"
    if any(not name.startswith(PROPORTIONAL_SETS) for name in args.sets.split(",")):
        COPYRIGHTS.append(ADOBE_COPYRIGHT)  # CJK の組 (Source Han Sans から作った Noto Sans JP など) がある
    COPYRIGHTS.append(OWN_COPYRIGHT)
    layout, layout_note = None, ""
    if args.vertical:
        keys = set(glyphs) | set(noto_codes)
        layout = vertical_layout(TTFont(args.vertical), keys, latin_codes, TTFont(args.base_table) if args.base_table else None)
        layout_note = ", vertical " + "/".join(f"{tag} {len(m)}" for tag, m in layout[1].items())
        layout_note += f" ({len([k for k in keys if is_vertical(k)])} vertical glyphs)"
    with Pool() as pool:
        for style in args.weights.split(","):
            noto = notos_for(style)
            note = "".join(f", {len([c for c in codes if c in noto])} from {name} at weight {weight[style]}"
                           for (name, _, codes, _), weight in zip(sources, weights))
            note += kern_note + layout_note
            out = build(glyphs, style, args.caps, base / f"{args.name}-{style}.ttf", pool, noto, kerning, layout, ring_geometry)
            print(f"wrote {out} ({len(set(glyphs) | set(noto))} glyphs, stroke {WEIGHTS[style][1]}, caps {args.caps}{note}, {out.stat().st_size // 1024} KB)", flush=True)
        if args.variable:
            if args.caps != "flat-miter":
                raise SystemExit("--variable needs --caps flat-miter")
            notos = [notos_for(style, overlaps=True) for style in WEIGHTS]
            out = build_variable(glyphs, base / f"{args.name}[wght].ttf", base / "masters", pool, notos, kerning, layout, ring_geometry)
            print(f"wrote {out} (wght {min(w for w, _ in WEIGHTS.values())}-{max(w for w, _ in WEIGHTS.values())}, masters {', '.join(WEIGHTS)}, {out.stat().st_size // 1024} KB)", flush=True)
    if args.metrics:
        fit_win_metrics(base, args.name)


if __name__ == "__main__":
    main()

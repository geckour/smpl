# 字数の少ないアルファベットと文字ごとのファミリーの文字 (alphabets.py) の GSUB・GPOS の検査: 同じ文を、元のフォント (fonts/NotoSans<文字>-Thin.ttf) と組み立てた
# フォントで HarfBuzz (hb-shape) に組ませて比べる (12-10 から。GSUB・GPOS を全部引き継ぐので)。
#   文: 文字ごとに、字だけ・字 + 記号 (その文字の記号と、引き継いだ英字の組の結合文字) の全部・字の全部の 2 字の並び (1 行に「a b a c a d …」)・
#       既定で入らない feature (ss01・case など) を入れた字の並び。どの行も、その文字の文として組む (--script。12-10 から)。英字の組と
#       重なる結合文字を文字の決まらない字 (◌ など) に付けた行は作らない (cases)。ベンガル文字・デーヴァナーガリー・グジャラート文字・グルムキー文字・タミル文字・テルグ文字・カンナダ文字・マラヤーラム文字・オリヤー文字・シンハラ文字・ミャンマー文字・クメール文字・アラビア文字は、結合子音などの行も足す (EXTRA_LINES。12-10 から)
#   見るもの: (1) 字形の並びと字の切れ目 (cluster) が同じか (元の字形の名前をこのフォントの名前に直して比べる)
#             (2) 送りの差が、字の送り幅の差と同じか (カーニングが同じか。送りがどちらも 0 の字は除く)
#             (3) 字の切れ目ごとに、土台の字から見た記号の位置が同じか。このフォントの字は送り幅を広げて右へずらし (ずらし分 = (送り幅 -
#                 中心線のデータの送り幅) / 2)、英字の組と重なる結合文字は元と形の位置がずれている (alphabets.shared_marks) ので、
#                 その分を足して比べる。記号 (送り 0) は切れ目の中の直前の送り幅のある字から、切れ目の中のほかの送り幅のある字は規則が
#                 足したずらしだけを比べる (12-10 から)。切れ目の頭にある送り 0 の字 (ベンガルの দ্ধ の部品) は、前の切れ目の字からも
#                 測る (12-10 から)。ただし、元のフォントでもこのフォントでも x を合わせていない記号 (どちらも dx が 0 で、dy が同じ。句読点の後ろの記号・デーヴァナーガリーのヴェーダの記号など。字の送りの後ろに置かれるだけで、このフォントでは送り幅を広げた分ずれる。英字の組の付かない記号と同じ) は良しとする
#   食い違いが LIMIT 単位を超える行があれば、終了コード 1
#   文字ごとのファミリー (タイ・ラオなど。12-10 から) は --alphabets=Thai のように、そのファミリーの文字を渡す (既定は字数の少ないアルファベットの 5 つ)
# 使い方: python3 -I tools/check_layout.py build smplJP-Regular.ttf … [--alphabets=Thai]
import json
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).parent))
import alphabets  # noqa: E402
import build_font as bf  # noqa: E402

FONTS = Path(__file__).parent.parent / "fonts"
LIMIT = 1  # 単位 (1 em = 1000)。可変フォントを切り出すときの丸め
DEFAULT_FEATURES = {"ccmp", "locl", "rlig", "liga", "clig", "calt", "kern", "mark", "mkmk", "dist", "abvm", "blwm", "curs"}


# OpenType の script のタグ → HarfBuzz に渡す ISO 15924 の名前 (ここにないものは、タグの頭を大文字にしたもの)
ISO_SCRIPTS = {"lao ": "Laoo", "bng2": "Beng", "dev2": "Deva", "gjr2": "Gujr", "gur2": "Guru", "tml2": "Taml", "tel2": "Telu", "knd2": "Knda", "mlm2": "Mlym", "ory2": "Orya", "mym2": "Mymr"}
# その文字だけに足す文 (文字の名前 → 字のコードポイントから行を作る関数)。下の bengali_lines
EXTRA_LINES = {}


def shape(font_path, lines, features=None, script=None):
    """lines を 1 行ずつ組んだ結果 (行ごとに [{g, cl, dx, dy, ax, ay}])。script: 行をその文字の文として組む (OpenType のタグ。12-10 から。
    HarfBuzz は行の最初の字から文字を決めるので、輪のあるラオ文字のフォントにあるタイ文字 ๏ ๛ が先に来る行は、タイ文字の文として組まれ、
    このフォントにない文字なので DFLT の規則に落ちる。実際の文は、アプリが文字ごとに区切ってから組む)"""
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False) as f:
        f.write("\n".join(lines) + "\n")
    command = ["hb-shape", "--output-format=json", f"--text-file={f.name}"] + ([f"--features={features}"] if features else []) + \
        ([f"--script={ISO_SCRIPTS.get(script, script.strip().title())}"] if script else []) + [str(font_path)]
    output = subprocess.run(command, capture_output=True, text=True, check=True).stdout.splitlines()
    Path(f.name).unlink()
    if len(output) != len(lines):
        raise SystemExit(f"hb-shape returned {len(output)} lines for {len(lines)}")
    return [json.loads(line) for line in output]


def positions(glyphs):
    """字ごとの (x, y) (ペンの位置 + ずらし)"""
    pen, result = 0, []
    for g in glyphs:
        result.append((pen + g["dx"], g["dy"]))
        pen += g["ax"]
    return result


def bengali_lines(codes):
    """ベンガル文字の結合子音などの文 (12-10 から): 子音 + ্ + 子音 の全部・レフ (র্ + 子音 + 母音記号)・ヤファラ・ラファラ・子音 3 つ・
    結合子音 + 母音記号・子音 + 母音記号・ZWJ と ZWNJ を挟んだ形。字と記号の行 (cases) だけでは、結合子音の置き換えを通らないため"""
    have = set(codes)
    cons = [chr(c) for c in list(range(0x0995, 0x09BA)) + [0x09DC, 0x09DD, 0x09DF] if c in have and unicodedata.category(chr(c)) == "Lo"]
    signs = [chr(c) for c in (0x09BE, 0x09BF, 0x09C0, 0x09C1, 0x09C2, 0x09C3, 0x09C4, 0x09C7, 0x09C8, 0x09CB, 0x09CC, 0x09D7, 0x0981, 0x0982, 0x0983)
             if c in have]
    virama, ra, ya = "\u09CD", "\u09B0", "\u09AF"
    lines = [a + virama + b for a in cons for b in cons]
    lines += [ra + virama + c + s for c in cons for s in ("", "\u09BF", "\u09C0", "\u09BE", "\u09CB")]
    lines += [c + virama + ya + s for c in cons for s in ("", "\u09BE", "\u09C7")]
    lines += [c + virama + ra + s for c in cons for s in ("", "\u09C1", "\u09C2", "\u09C3")]
    lines += [a + virama + b + virama + c for a, b in ("কষ", "নত", "নদ", "সত", "জঞ", "মপ", "ঙক", "নড") for c in (ra, ya, "\u09AC", "\u09A3")]
    lines += [a + virama + b + s for a, b in ("কষ", "ঙগ", "জঞ", "হম", "তত", "ষণ", "শচ", "দধ") for s in signs]
    lines += [c + s for c in cons for s in signs]
    lines += [ra + "\u200D" + virama + ya, ra + virama + "\u200D" + ya, "ত" + virama + "\u200D", "ক" + virama + "\u200C" + "ষ",
              "ক" + "\u200D" + virama + "ষ"]
    return lines


EXTRA_LINES["Bengali"] = bengali_lines


def devanagari_lines(codes, offset=0, more_cons=(), more_signs=()):
    """デーヴァナーガリーの結合子音などの文 (12-10 から): 子音 + ् + 子音 の全部・レフ (र् + 子音 + 母音記号)・子音 + ् + र と य・子音 3 つ・
    結合子音 + 母音記号・子音 + 母音記号・र + ु ू・ZWJ と ZWNJ を挟んだ形 (半分の形・睫毛形の र など)。
    offset: 同じ並びの文字 (グジャラート文字は 0x180。12-10 から) で、デーヴァナーガリーの字をずらして同じ文を作る。more_cons・more_signs:
    その文字にしかない子音・記号 (ずらさない)"""
    have = set(codes)

    def moved(text):
        return "".join(chr(ord(c) + offset) if 0x0900 <= ord(c) <= 0x097F else c for c in text)

    cons = [chr(c + offset) for c in list(range(0x0915, 0x093A)) + list(range(0x0958, 0x0960))] + [chr(c) for c in more_cons]
    cons = [c for c in cons if ord(c) in have and unicodedata.category(c) == "Lo"]
    signs = [chr(c + offset) for c in list(range(0x093E, 0x094D)) + [0x0962, 0x0963, 0x0901, 0x0902, 0x0903]] + [chr(c) for c in more_signs]
    signs = [s for s in signs if ord(s) in have and ord(s) != 0x094D + offset]
    virama, ra, ya = moved("\u094D"), moved("\u0930"), moved("\u092F")
    lines = [a + virama + b for a in cons for b in cons]
    lines += [ra + virama + c + moved(s) for c in cons for s in ("", "\u093F", "\u0940", "\u093E", "\u094B", "\u0902")]
    lines += [c + virama + ya + moved(s) for c in cons for s in ("", "\u093E", "\u0947")]
    lines += [c + virama + ra + moved(s) for c in cons for s in ("", "\u093F", "\u0941", "\u0942", "\u0943")]
    lines += [moved(a + "\u094D" + b + "\u094D") + c for a, b in ("कष", "नत", "सत", "जञ", "दध", "दय", "हम", "शच", "षट", "ङक") for c in (ra, ya, moved("\u0935"), moved("\u092E"))]
    lines += [moved(a + "\u094D" + b) + s for a, b in ("कष", "जञ", "तत", "दद", "दध", "दव", "हम", "हय", "शर", "टट", "डड", "ठठ") for s in signs]
    lines += [c + s for c in cons for s in signs]
    lines += [moved(t) for t in (ra + "\u0941", ra + "\u0942", "\u0930\u094D\u200D\u092F", "\u0930\u200D\u094D\u092F", "\u0915\u094D\u200D\u0937",
                                 "\u0915\u094D\u200C\u0937", "\u0915\u094D\u200D", "\u0924\u094D\u200D\u0924", "\u0926\u094D\u200C\u0927")]
    # その文字にない字を含む行は外す (グルムキーには ष などがない。12-10 から。デーヴァナーガリーとグジャラートの行は変わらない)
    return [line for line in lines if all(ord(c) in have or c in "\u200C\u200D" for c in line)]


EXTRA_LINES["Devanagari"] = devanagari_lines
# グジャラート文字 (12-10 から): デーヴァナーガリーと同じ文を 0x180 ずらして。ૹ (0AF9) と ૺ〜૿ (0AFA〜0AFF) はグジャラートだけの字
EXTRA_LINES["Gujarati"] = lambda codes: devanagari_lines(codes, 0x180, (0x0AF9,), range(0x0AFA, 0x0B00))
# グルムキー文字 (12-10 から): 0x100 ずらして。ਂ ੰ (ティッピー) ੱ (アダク) ੵ (ヤカシュ) ੑ (ウダート) はグルムキーだけの記号
EXTRA_LINES["Gurmukhi"] = lambda codes: devanagari_lines(codes, 0x100, (), (0x0A70, 0x0A71, 0x0A75, 0x0A51))
# タミル文字 (12-10 から): 0x280 ずらして。ௗ (長さの記号) はタミルだけの記号。ஸ்ரீ と க்ஷ も足す
EXTRA_LINES["Tamil"] = lambda codes: devanagari_lines(codes, 0x280, (), (0x0BD7,)) + ["\u0BB8\u0BCD\u0BB0\u0BC0", "\u0B95\u0BCD\u0BB7", "\u0BB6\u0BCD\u0BB0\u0BC0"]
# テルグ文字 (12-11 から): 0x300 ずらして。ఀ ఄ (上に付く点) ఼ (ヌクタ) ౕ ౖ (長さの記号) はテルグだけの記号
EXTRA_LINES["Telugu"] = lambda codes: devanagari_lines(codes, 0x300, (), (0x0C00, 0x0C04, 0x0C3C, 0x0C55, 0x0C56))
# カンナダ文字 (12-11 から): 0x380 ずらして。಼ (ヌクタ) ೕ ೖ (長さの記号) ೳ (右上に付く点) はカンナダだけの記号
EXTRA_LINES["Kannada"] = lambda codes: devanagari_lines(codes, 0x380, (), (0x0CBC, 0x0CD5, 0x0CD6, 0x0CF3))
# マラヤーラム文字 (12-11 から): 0x400 ずらして。ഺ (子音) ഀ (上に付く点) ഻ ഼ (縦棒・丸のヴィラーマ) ൗ (長さの記号) はマラヤーラムだけの字。
# 子音 + ് + ZWJ のチッル (ണ്‍ ന്‍ ര്‍ ല്‍ ള്‍) と、点のレフ (ൎക) も足す
EXTRA_LINES["Malayalam"] = lambda codes: devanagari_lines(codes, 0x400, (0x0D3A,), (0x0D00, 0x0D3B, 0x0D3C, 0x0D57)) + \
    [c + "\u0D4D\u200D" for c in "\u0D23\u0D28\u0D30\u0D32\u0D33"] + ["\u0D4E\u0D15", "\u0D4E\u0D2F"]
# オリヤー文字 (12-11 から): 0x200 ずらして。ୱ (子音) ଼ (ヌクタ) ୕ (上の線) ୖ ୗ (長さの記号) はオリヤーだけの字
EXTRA_LINES["Oriya"] = lambda codes: devanagari_lines(codes, 0x200, (0x0B71,), (0x0B3C, 0x0B55, 0x0B56, 0x0B57))


def sinhala_lines(codes):
    """シンハラ文字の結合子音などの文 (12-11 から。ほかのインド系と字の並びが違うので、デーヴァナーガリーの文をずらさずに作る): 子音 + ් + ZWJ + 子音
    (結合子音)・子音 + ZWJ + ් + 子音 (触れ合う字)・子音 + ් + ZWJ + ය と ර (ヤンサヤ・ラカーランサヤ)・ර + ් + ZWJ + 子音 (レーパヤ)・
    子音 + 母音記号・子音 + ්"""
    have = set(codes)
    cons = [chr(c) for c in range(0x0D9A, 0x0DC7) if c in have and unicodedata.category(chr(c)) == "Lo"]
    signs = [chr(c) for c in list(range(0x0DCF, 0x0DE0)) + [0x0DF2, 0x0DF3, 0x0D81, 0x0D82, 0x0D83] if c in have]
    al, zwj, ya, ra = "\u0DCA", "\u200D", "\u0DBA", "\u0DBB"
    lines = [a + al + zwj + b for a in cons for b in cons]
    lines += [a + zwj + al + b for a in cons for b in cons]
    lines += [c + al + zwj + ya + s for c in cons for s in ("", "\u0DCF", "\u0DD2")]
    lines += [c + al + zwj + ra + s for c in cons for s in ("", "\u0DCF", "\u0DD2", "\u0DD4")]
    lines += [ra + al + zwj + c + s for c in cons for s in ("", "\u0DCF", "\u0DD2", "\u0DD3")]
    lines += [c + s for c in cons for s in signs] + [c + al for c in cons]
    return lines


EXTRA_LINES["Sinhala"] = sinhala_lines


def myanmar_lines(codes):
    """ミャンマー文字の文 (12-11 から。ほかのインド系と字の並びが違うので、新しく作る): 子音 + ္ + 子音 (重ねる子音)・င်္ + 子音 (キンズィ)・
    子音 + 脇に付く記号 (ျ ြ ွ ှ とその組み合わせ) + 母音記号・子音 + 母音記号や声調の記号"""
    have = set(codes)
    cons = [chr(c) for c in range(0x1000, 0x1021) if c in have]
    signs = [chr(c) for c in list(range(0x102B, 0x1033)) + [0x1036, 0x1037, 0x1038, 0x103A] if c in have]
    medials = ["\u103B", "\u103C", "\u103D", "\u103E", "\u103B\u103D", "\u103C\u103D", "\u103D\u103E", "\u103B\u103E", "\u103C\u103E",
               "\u103B\u103D\u103E"]
    lines = [a + "\u1039" + b for a in cons for b in cons]
    lines += ["\u1004\u103A\u1039" + c + s for c in cons for s in ("", "\u102C", "\u102D", "\u1031\u102C")]
    lines += [c + m + s for c in cons for m in medials for s in ("", "\u102C", "\u102D", "\u102F", "\u1031", "\u1036", "\u1037", "\u1031\u102C\u103A")]
    lines += [c + s for c in cons for s in signs] + [c + "\u1031\u102C" for c in cons] + [c + "\u102D\u102F" for c in cons]
    return lines


EXTRA_LINES["Myanmar"] = myanmar_lines


def khmer_lines(codes):
    """クメール文字の文 (12-11 から。ほかのインド系と字の並びが違うので、新しく作る): 子音 + ្ + 子音 (下に付く形)・子音 + ្ + 子音 + 母音記号・
    子音 + ្ + 子音 + ្ + 子音・子音 + 母音記号や記号・子音 + レジスターの記号 (៉ ៊) + 母音記号"""
    have = set(codes)
    cons = [chr(c) for c in range(0x1780, 0x17A3) if c in have]
    vowels = [chr(c) for c in range(0x17B6, 0x17C6) if c in have]
    signs = [chr(c) for c in list(range(0x17C6, 0x17D2)) + [0x17D3, 0x17DD] if c in have]
    coeng = "\u17D2"
    lines = [a + coeng + b for a in cons for b in cons]
    lines += [a + coeng + b + v for a in cons for b in ("\u1780", "\u1784", "\u178F", "\u1798", "\u179A", "\u179B", "\u179C", "\u179F") for v in ("\u17B6", "\u17B7", "\u17BB", "\u17C1", "\u17C4")]
    lines += [a + coeng + b + coeng + c for a in ("\u179F", "\u1784", "\u1793") for b in cons for c in ("\u179A", "\u1799", "\u179C")]
    lines += [c + v for c in cons for v in vowels + signs]
    lines += [c + r + v for c in cons for r in ("\u17C9", "\u17CA") for v in ("", "\u17B7", "\u17B8", "\u17B9", "\u17BA", "\u17BE")]
    return lines


EXTRA_LINES["Khmer"] = khmer_lines


def arabic_lines(codes):
    """アラビア文字の文 (12-11 から): 字ごとに語頭・語中・語尾の形 (字 + ب・ب + 字 + ب・ب + 字)・ラーム・アリフの合字・記号 (ハラカート) の付いた形・
    ZWJ と ZWNJ を挟んだ形"""
    have = set(codes)
    letters = [chr(c) for c in list(range(0x0620, 0x064B)) + list(range(0x066E, 0x06D4)) + list(range(0x0750, 0x0780)) + list(range(0x08A0, 0x08C9))
               if c in have and unicodedata.category(chr(c)) == "Lo"]
    beh, lam = "\u0628", "\u0644"
    marks = [chr(c) for c in range(0x064B, 0x0653) if c in have]
    lines = [c + beh for c in letters] + [beh + c + beh for c in letters] + [beh + c for c in letters]
    lines += [lam + a for a in "\u0627\u0622\u0623\u0625\u0671\u0672\u0673" if ord(a) in have] + [beh + lam + a for a in "\u0627\u0622\u0623\u0625" if ord(a) in have]
    lines += [beh + m + beh for m in marks] + [beh + "\u0651" + m for m in marks if m != "\u0651"]
    lines += [c + "\u200D" for c in letters] + ["\u200D" + c + "\u200D" for c in letters] + [beh + "\u200C" + beh]
    # 数字の記号 + アラビア・インド数字 (数字は小さな形に置き換わり、記号は数字の数に合う長さの形になる)
    signs = [chr(c) for c in (0x0600, 0x0601, 0x0602, 0x0603, 0x0604, 0x0605, 0x06DD, 0x0890, 0x0891, 0x08E2) if c in have]
    lines += [m + "\u0661\u0662\u0663\u0664"[:n] for m in signs for n in (1, 2, 3, 4)] + [m + "\u06F1\u06F2\u06F3" for m in signs]
    return lines


EXTRA_LINES["Arabic"] = arabic_lines


def cases(source: TTFont, codes, shared, name=None):
    """[(文の行, feature)]"""
    marks = [c for c in list(codes) + list(shared) if unicodedata.category(chr(c)).startswith("M")]
    bases = [c for c in codes if not unicodedata.category(chr(c)).startswith("M")]
    # 英字の組と重なる結合文字を、文字の決まらない字 (◌・NBSP・記号。字の分類が L でないもの) に付けた行は比べない (12-10): その文は DFLT の
    # 規則で組まれ、このフォントの DFLT では英字の組の feature を先に使う (merge_layout) ので、元のフォントの付け方にならない (輪のあるタイの ◌̃)
    lines = [chr(b) for b in bases] + [chr(b) + chr(m) for b in bases for m in marks
                                       if not (m in shared and not unicodedata.category(chr(b)).startswith("L"))]
    lines += ["".join(chr(a) + chr(b) for b in bases) for a in bases]
    if name in EXTRA_LINES:
        lines += EXTRA_LINES[name](codes)
    result = [(lines, None)]
    tags = sorted({r.FeatureTag for r in source["GSUB"].table.FeatureList.FeatureRecord}) if "GSUB" in source else []
    for tag in tags:
        if tag not in DEFAULT_FEATURES:
            result.append((["".join(chr(b) for b in bases)], tag))
    return result


def main():
    script_names = alphabets.NAMES
    for arg in [a for a in sys.argv if a.startswith("--alphabets=")]:
        script_names = tuple(arg.split("=", 1)[1].split(","))
    argv = [a for a in sys.argv if not a.startswith("--alphabets=")]
    base, names = Path(argv[1]), argv[2:]
    data = {}
    for name in ("latin", "latinshared") + tuple(f"alpha-{n.lower()}{part}" for n in script_names for part in ("", "-forms")):
        if (base / f"{name}.txt").exists():
            data.update(bf.read(base / f"{name}.txt", latin=True))
    data_advance = {bf.glyph_name(key): value[0] for key, value in data.items()}
    reference = TTFont(FONTS / "NotoSans-Thin.ttf")
    latin_codes = {ord(c) for c in (base / "latin-chars.txt").read_text(encoding="utf-8")}
    scripts = []  # (文字の名前, 元のフォントのパス, 元のフォント, 名前の付け替え, 結合文字のずれ (このフォントの名前), 組む文)
    for name in script_names:
        path = alphabets.font_path(FONTS, name)
        source = TTFont(path)
        tag, cmap = alphabets.script_tag(source), source.getBestCmap()
        codes = [ord(c) for c in (base / f"alpha-{name.lower()}-chars.txt").read_text(encoding="utf-8")]
        shared = alphabets.shared_marks(source, reference, latin_codes)
        rename = {cmap[c]: bf.glyph_name(c) for c in codes + list(shared)}
        latin_only = {g for c, g in cmap.items() if c in latin_codes and c not in set(codes) | set(shared)}
        if 0x20 in cmap:  # HarfBuzz は、見えない字 (CGJ など) を空白の字形で置く (12-10。輪のあるラオ文字のフォントの ͏)
            rename.setdefault(cmap[0x20], bf.glyph_name(0x20))
        prefix = alphabets.glyph_prefix(source)  # 字の名前の頭 (ラオ文字のタグ「lao 」の空白は除く。12-12 から)
        for line in (base / f"alpha-{name.lower()}-forms-glyphs.txt").read_text(encoding="utf-8").splitlines():
            ours = line.split("\t")[1]
            rename[ours[len(prefix) + 1:]] = ours
        moves = {bf.glyph_name(c): delta for c, delta in shared.items()}
        expected = [(lines, features, shape(path, lines, features, tag)) for lines, features in cases(source, codes, shared, name)]
        scripts.append((name, source, rename, moves, expected, tag, latin_only))
    failed = False
    for font_name in names:
        font = TTFont(base / font_name)
        hmtx = font["hmtx"]
        shift = {g: (hmtx[g][0] - data_advance[g]) / 2 for g in font.getGlyphOrder() if g in data_advance}
        report = []
        for name, source, rename, moves, expected, tag, latin_only in scripts:
            src_hmtx = source["hmtx"]
            # 元のフォントで記号 (GDEF のクラス 3) の字のうち、規則で横に動かされたもの (dx が 0 でない) は、送り幅があっても土台の字に付いた記号として比べる
            # (タミルの ஂ は送り幅 324 のまま、mark の規則で前の字の上に戻される。12-10 から。ா ி など、記号の分類でもペンの位置に並ぶ母音記号は dx が 0)
            classes = source["GDEF"].table.GlyphClassDef.classDefs if "GDEF" in source and source["GDEF"].table.GlyphClassDef else {}
            spacing = lambda glyph: glyph["ax"] != 0 and not (classes.get(glyph["g"]) == 3 and glyph["dx"] != 0)  # noqa: E731
            sequence, advance, placement, glyph_count, examples = 0, 0, 0, 0, []
            for lines, features, src_runs in expected:
                runs = shape(base / font_name, lines, features, tag)
                for text, src, got in zip(lines, src_runs, runs):
                    mapped = [rename.get(g["g"], "?" + g["g"]) for g in src]
                    # 元のフォントで空白と NBSP が同じ字形のとき (アラビア文字。12-11 から)、HarfBuzz が見えない字 (ZWSP など) を置く空白の字形は、
                    # このフォントでは英字の組の space (NBSP はその文字のフォントの字形のまま)。どちらも見えない送り 0 の字形なので、同じものとして比べる
                    space = source.getBestCmap().get(0x20)
                    if len(src) == len(got):
                        mapped = [o["g"] if s["g"] == space and o["g"] == bf.glyph_name(0x20) else m for m, s, o in zip(mapped, src, got)]
                        # 元の置き換え先が、このフォントでは英字の組から入れた字の字形 (アラビア文字の aalt で ؛ ، を U+204F・U+2E41 に。12-11 から) の
                        # 所は比べない (この文字のフォントの規則には、英字の組の字形を入れていないので、置き換えが起きない)
                        mapped = [o["g"] if m.startswith("?") and s["g"] in latin_only else m for m, s, o in zip(mapped, src, got)]
                    if mapped != [g["g"] for g in got] or [g["cl"] for g in src] != [g["cl"] for g in got]:
                        sequence += 1
                        if len(examples) < 8:
                            examples.append(f"seq {text[:6]}{'+' + features if features else ''}: {mapped[:4]} vs {[g['g'] for g in got][:4]}")
                        continue
                    glyph_count += len(got)
                    src_pos, got_pos = positions(src), positions(got)
                    for s, g in zip(src, got):
                        # 送りがどちらも 0 の字は比べない (HarfBuzz が見えない字を送り 0 の空白の字形で置く。12-10。輪のあるラオ文字の ͏)
                        if (s["ax"] or g["ax"]) and abs((g["ax"] - s["ax"]) - (hmtx[g["g"]][0] - src_hmtx[s["g"]][0])) > LIMIT:
                            advance += 1
                            if len(examples) < 8:
                                examples.append(f"advance {text[:6]}: {g['g']} {g['ax']} vs {s['ax']}")
                    clusters = {}
                    for i, s in enumerate(src):
                        clusters.setdefault(s["cl"], []).append(i)
                    for members in clusters.values():
                        b = next((i for i in members if spacing(src[i])), members[0])
                        offset = lambda i: (shift.get(got[i]["g"], 0) + moves.get(got[i]["g"], (0, 0))[0], moves.get(got[i]["g"], (0, 0))[1])  # noqa: E731
                        for i in members:
                            # 記号 (送り 0) は、切れ目の中の直前の送り幅のある字から測る (12-10。「າຳຳຳ」は 1 つの切れ目になり、ໍ はそれぞれ
                            # 直前の າ に付く)。直前にない (右から左の文で記号が先に並ぶなど) ときは、切れ目の最初の送り幅のある字から
                            k = max((j for j in members if j < i and spacing(src[j])), default=b) if not spacing(src[i]) else b
                            ox, oy = offset(i)
                            bx, by = offset(k)
                            dx = (got_pos[i][0] + ox - got_pos[k][0] - bx) - (src_pos[i][0] - src_pos[k][0])
                            dy = (got_pos[i][1] + oy - got_pos[k][1] - by) - (src_pos[i][1] - src_pos[k][1])
                            if i != b and spacing(src[i]):
                                # 切れ目の中の送り幅のある字 (タイの ำ を分けた า・ラオの ຺ など。12-10): 土台の字に付けず、ペンの位置に並ぶので、
                                # 間の字の送り幅を広げた分だけ離れる (送りは上で見ている)。規則が足したずらしだけを比べる
                                dx, dy = got[i]["dx"] - src[i]["dx"], got[i]["dy"] - src[i]["dy"]
                            # x を合わせる規則がどちらにもなく、縦のずらしが同じ記号 (デーヴァナーガリーのヴェーダの記号は dy だけ。12-10 から) も、付けていない
                            # 記号と同じ扱い (前の字の後ろのペンの位置に置かれ、送り幅を広げた分だけ寄る)
                            unattached = i != b and src[i]["ax"] == 0 and not (src[i]["dx"] or got[i]["dx"]) and src[i]["dy"] == got[i]["dy"]
                            if max(abs(dx), abs(dy)) > LIMIT and src[i]["ax"] == 0 and not any(j < i and src[j]["ax"] != 0 for j in members):
                                # 切れ目の頭にある送り 0 の字 (ベンガルの দ্ধ の部品など。12-10): HarfBuzz が次の母音記号と同じ切れ目に入れるが、
                                # 実際は前の切れ目の字 (ধ্ の半分の形) に重ねて置く。前の送り幅のある字から測っても比べ、合えばよしとする
                                prev = max((j for j in range(i) if src[j]["ax"] != 0), default=None)
                                if prev is not None:
                                    px, py = offset(prev)
                                    ex = (got_pos[i][0] + ox - got_pos[prev][0] - px) - (src_pos[i][0] - src_pos[prev][0])
                                    ey = (got_pos[i][1] + oy - got_pos[prev][1] - py) - (src_pos[i][1] - src_pos[prev][1])
                                    if max(abs(ex), abs(ey)) <= LIMIT:
                                        dx, dy = ex, ey
                            if max(abs(dx), abs(dy)) > LIMIT and classes.get(src[i]["g"]) == 3:
                                # 記号のクラスの字は、ほかの 2 つの測り方でも比べ、どちらかで合えばよしとする (12-11 から。テルグ文字):
                                # 送り幅のある字は規則が足したずらしだけ (ృ ౄ は送り幅 472 のまま、dist の規則でペンの位置から右にずらされる)、
                                # 送り 0 の字は記号のクラスでない直前の字から (క్రు の下の ర は、送り幅のある母音記号 ు を飛ばして క に付く)
                                tries = [(got[i]["dx"] - src[i]["dx"], got[i]["dy"] - src[i]["dy"])] if src[i]["ax"] != 0 else []
                                root = max((j for j in members if j < i and classes.get(src[j]["g"]) != 3 and src[j]["ax"] != 0), default=None)
                                if src[i]["ax"] == 0 and root is not None and root != k:
                                    rx, ry = offset(root)
                                    tries.append(((got_pos[i][0] + ox - got_pos[root][0] - rx) - (src_pos[i][0] - src_pos[root][0]),
                                                  (got_pos[i][1] + oy - got_pos[root][1] - ry) - (src_pos[i][1] - src_pos[root][1])))
                                dx, dy = min([(dx, dy)] + tries, key=lambda d: max(abs(d[0]), abs(d[1])))
                            if max(abs(dx), abs(dy)) > LIMIT and i - 1 in members and src[i - 1]["ax"] == 0 and \
                                    not (src[i - 1]["dx"] or got[i - 1]["dx"]) and src[i - 1]["dy"] == got[i - 1]["dy"]:
                                # 送り 0 でどこにも付かず、ペンの位置に置かれた字 (下の unattached と同じ) に付いた記号 (12-11 から。マラヤーラム文字の
                                # ◌ ൎ ഻ の ഻ は、◌ に付かない点のレフ ൎ に付き、ൎ് の ൎ は ◌ のあとの ് に付く): その字と一緒に寄るので、その字からも測る
                                px, py = offset(i - 1)
                                ex = (got_pos[i][0] + ox - got_pos[i - 1][0] - px) - (src_pos[i][0] - src_pos[i - 1][0])
                                ey = (got_pos[i][1] + oy - got_pos[i - 1][1] - py) - (src_pos[i][1] - src_pos[i - 1][1])
                                if max(abs(ex), abs(ey)) < max(abs(dx), abs(dy)):
                                    dx, dy = ex, ey
                            if max(abs(dx), abs(dy)) > LIMIT and not unattached:
                                placement += 1
                                if len(examples) < 8:
                                    examples.append(f"place {text[:6]}: {got[i]['g']} on {got[k]['g']} off by ({dx:.0f}, {dy:.0f})")
            lines_total = sum(len(lines) for lines, _, _ in expected)
            failed |= bool(sequence or advance or placement)
            report.append(f"{name} {lines_total} lines/{glyph_count} glyphs: sequence {sequence}, advance {advance}, placement {placement}"
                          + (" (" + "; ".join(examples) + ")" if examples else ""))
        print(f"{font_name}: " + " | ".join(report), flush=True)
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()

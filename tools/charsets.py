# フォントに入れる文字を書き出す:
#   latin = Noto Sans Thin から作る字。表示できる ASCII の 95 字と、
#           - Noto Sans Thin の cmap にあるラテン・ギリシャ・キリル文字 (Unicode の名前に LATIN・GREEK・CYRILLIC を含む字。2,026 字。
#             Noto Sans JP にもある字は、こちらが勝つ。12-09 のあなたの「a」)
#           - Noto Sans Thin の cmap にあって Noto Sans JP Thin にない、ほかの字 (記号・句読点・修飾文字・結合文字の区画など。空白と
#             制御の字は除く。698 字。12-09 のあなたの「3: a」。Noto Sans JP にもある記号 (“ ” … × など 101 字) は日本語の側のまま)
#           - Noto Sans Thin の cmap にある結合文字 (Mn・Mc・Me)。Noto Sans JP にもある ◌̀ ◌́ ◌̄ ◌̇ ◌̌ (U+0300 0301 0304 0307 030C) の
#             5 字も、英字の記号の位置合わせ (mark・mkmk) が効くよう、こちらに入れる (12-09 のあなたの「a」)。注音符号の声調を縦書きで
#             この 5 字に置き換える 3 組 (ˇ → ◌̌ など) は、置き換え先が英字の組になるので入らない
#   latinshared = 英字の記号の組 (12-10 から。文字ごとのファミリー (英字 + タイなど。CJK の組がない) にだけ入れる): latin に入れず日本語の
#           側に任せた、Noto Sans JP にもある Noto Sans Thin の字 (“ ” … × – — など)。制御・書式の字と、alphabets.OWN_BASES (NBSP・◌。
#           その文字のフォントのものを使う) は除く。97 字
#   kana = ひらがな・カタカナと、かなの文で使う記号 (試作の見本と、許容を比べる見本に使う)
#   ファミリーごとの字 (12-09 から Noto と同じく地域ごとのファミリー。あなたの「1: c」「Noto の分け方を踏襲したいです」):
#   jp・kr・sc・tc・hk = Noto Sans JP・KR・SC・TC・HK Thin の cmap にある字のうち、制御文字と ASCII を除いた全部。ただし kr はハングル
#        (Unicode の名前に HANGUL を含む字) を除く
#   hangul = Noto Sans KR Thin のハングル (音節 11,172 字・字母・互換字母・丸囲みなど)。glyphs.sh が輪の引き直し (--rings) を付けて書き出し、
#        build_font.py は送り幅を広げない (12-09 のあなたの「1: a」「2: a」)。古いハングルの字母の組み合わせ (GSUB の ljmo・vjmo・tjmo) は
#        引き継がない
#   <ファミリー>vert-glyphs.txt = 縦書きで置き換える、cmap にない縦の字形 (vertical.py)。1 行に「字形の番号 タブ 名前 タブ 元のコードポイント (16 進)」。
#           元の字が、そのファミリーの字から作る字 (英字の組に入らない字) のものだけ。横の字形とほぼ同じ縦の字形 (ずれが vertical.SAME_SHAPE
#           より小さい。ふつうのかななど) は入れない (縦組みでも横の字形のまま。12-09 のあなたの「a」)
#   alpha-<文字>-chars.txt・alpha-<文字>-forms-glyphs.txt = 字数の少ないアルファベット (ヘブライ・アルメニア・ジョージア・チェロキー・
#           エチオピア。5 つのファミリーに共通の組 alphabets。12-10 から) の字と、置き換えで届く cmap にない字形 (形は <ファミリー>vert-glyphs.txt と
#           同じ。名前は「文字のタグ.元の名前」)。選び方は alphabets.py。文字ごとのファミリー (タイ・ラオなど。alphabets.FAMILIES。12-10 から) も
#           同じ形で書く (字は英字の組と英字の記号の組を除いたもの。ファミリーごとに別々に選ぶ)
import sys
import unicodedata
from pathlib import Path

from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).parent))
import alphabets  # noqa: E402
import vertical  # noqa: E402

out = Path(sys.argv[1])
fonts = Path(sys.argv[2])
SCRIPTS = ("LATIN", "GREEK", "CYRILLIC")
SKIPPED = ("Cc", "Cf", "Cs", "Zs", "Zl", "Zp")  # 制御・書式の字と空白 (足す字から除く)
latin_cmap = TTFont(fonts / "NotoSans-Thin.ttf", lazy=True).getBestCmap()
jp_font = TTFont(fonts / "NotoSansJP-Thin.otf", lazy=True)
cmap = jp_font.getBestCmap()


def wanted(code: int) -> bool:
    name = unicodedata.name(chr(code), "")
    if any(s in name for s in SCRIPTS) or unicodedata.category(chr(code)).startswith("M"):
        return True
    return code not in cmap and unicodedata.category(chr(code)) not in SKIPPED


latin = [chr(c) for c in range(0x20, 0x7F)] + [chr(c) for c in sorted(latin_cmap) if not 0x20 <= c <= 0x7E and wanted(c)]
kana = (
    [chr(c) for c in range(0x3041, 0x3097)]  # ぁ〜ゖ
    + [chr(c) for c in range(0x309B, 0x309F)]  # ゛゜ゝゞ
    + [chr(c) for c in range(0x30A1, 0x30FF)]  # ァ〜ヾ (・ー を含む)
    + [chr(c) for c in (0x3000, 0x3001, 0x3002, 0x300C, 0x300D, 0x300E, 0x300F, 0xFF01, 0xFF1F)]  # 全角の空き・、。「」『』！？
)
FAMILIES = ("JP", "KR", "SC", "TC", "HK")  # 地域ごとのファミリー (fonts/NotoSans<地域>-Thin.otf)
latin_codes = {ord(c) for c in latin}


def family_chars(font_cmap):
    return [chr(c) for c in sorted(font_cmap) if not 0x20 <= c <= 0x7E and unicodedata.category(chr(c)) not in ("Cc", "Cs") and c not in (0x0A, 0x0D)]


(out / "latin-chars.txt").write_text("".join(latin), encoding="utf-8")
(out / "kana-chars.txt").write_text("".join(kana), encoding="utf-8")
report = [f"latin {len(latin)}", f"kana {len(kana)}"]
family_codes = set()  # ファミリーの組の字 (字数の少ないアルファベットの組から除く)
for region in FAMILIES:
    font = jp_font if region == "JP" else TTFont(fonts / f"NotoSans{region}-Thin.otf", lazy=True)
    font_cmap = font.getBestCmap()
    chars = family_chars(font_cmap)
    groups = {region.lower(): chars}
    if region == "KR":
        groups = {"kr": [c for c in chars if "HANGUL" not in unicodedata.name(c, "")], "hangul": [c for c in chars if "HANGUL" in unicodedata.name(c, "")]}
    for name, group in groups.items():
        (out / f"{name}-chars.txt").write_text("".join(group), encoding="utf-8")
        report.append(f"{name} {len(group)}")
        family_codes |= {ord(c) for c in group}
    order = font.getGlyphOrder()
    vert = {name: (gid, code) for name, (gid, code) in vertical.unencoded(font, {ord(c) for c in chars} - latin_codes).items()
            if vertical.displacement(font, font_cmap[code], order[gid]) >= vertical.SAME_SHAPE}
    (out / f"{region.lower()}vert-glyphs.txt").write_text(
        "".join(f"{gid}\t{name}\t{code:04X}\n" for name, (gid, code) in sorted(vert.items(), key=lambda v: v[1][1])), encoding="utf-8")
    report.append(f"{region.lower()}vert {len(vert)}")
latin_font = TTFont(fonts / "NotoSans-Thin.ttf")


def write_alphabet(name, codes):
    """GSUB・GPOS を全部引き継ぐ文字の字と、置き換えで届く cmap にない字形を書く"""
    path = alphabets.font_path(fonts, name)
    font = TTFont(path)
    tag = alphabets.script_tag(font)
    shared = alphabets.shared_marks(font, latin_font, latin_codes)
    found = alphabets.forms(path, codes + list(shared))
    (out / f"alpha-{name.lower()}-chars.txt").write_text("".join(chr(c) for c in codes), encoding="utf-8")
    (out / f"alpha-{name.lower()}-forms-glyphs.txt").write_text(
        "".join(f"{gid}\t{tag}.{glyph}\t{code:04X}\n" for glyph, (gid, code) in found.items()), encoding="utf-8")
    report.append(f"{name.lower()} {len(codes)} + {len(found)} forms")


for name, codes in alphabets.chars(fonts, latin_codes | family_codes).items():
    write_alphabet(name, codes)
# 英字の記号の組と、文字ごとのファミリー (12-10 から)
latinshared = [chr(c) for c in sorted(latin_cmap) if c in cmap and c not in latin_codes and c not in alphabets.OWN_BASES
               and unicodedata.category(chr(c)) not in ("Cc", "Cf", "Cs")]
(out / "latinshared-chars.txt").write_text("".join(latinshared), encoding="utf-8")
report.append(f"latinshared {len(latinshared)}")
for name in alphabets.FAMILIES:
    write_alphabet(name, alphabets.family_chars(fonts, name, latin_codes | {ord(c) for c in latinshared}))
print(", ".join(report))

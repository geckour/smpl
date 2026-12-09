# フォントに入れる文字を書き出す:
#   latin = Noto Sans Thin から作る字。表示できる ASCII の 95 字と、
#           - Noto Sans Thin の cmap にあるラテン・ギリシャ・キリル文字 (Unicode の名前に LATIN・GREEK・CYRILLIC を含む字。2,026 字。
#             Noto Sans JP にもある字は、こちらが勝つ。12-09 のあなたの「a」)
#           - Noto Sans Thin の cmap にあって Noto Sans JP Thin にない、ほかの字 (記号・句読点・修飾文字・結合文字の区画など。空白と
#             制御の字は除く。698 字。12-09 のあなたの「3: a」。Noto Sans JP にもある記号 (“ ” … × など 101 字) は日本語の側のまま)
#           - Noto Sans Thin の cmap にある結合文字 (Mn・Mc・Me)。Noto Sans JP にもある ◌̀ ◌́ ◌̄ ◌̇ ◌̌ (U+0300 0301 0304 0307 030C) の
#             5 字も、英字の記号の位置合わせ (mark・mkmk) が効くよう、こちらに入れる (12-09 のあなたの「a」)。注音符号の声調を縦書きで
#             この 5 字に置き換える 3 組 (ˇ → ◌̌ など) は、置き換え先が英字の組になるので入らない
#   kana = ひらがな・カタカナと、かなの文で使う記号 (試作の見本と、許容を比べる見本に使う)
#   jp = Noto Sans JP Thin の cmap にある字のうち、制御文字と ASCII を除いた全部
#   kr = Noto Sans KR Thin の cmap にあって Noto Sans JP Thin にないハングル (Unicode の名前に HANGUL を含む字。音節 11,172 字と字母。
#        11,531 字。12-09 のあなたの「2: a, b, c の順に進めたいです」の a)。ハングルの互換字母 (ㄱ ㅏ など) は日本語の組にあり、輪郭も
#        同じなので、日本語の組のまま。Noto Sans KR にあって日本語にない漢字 662 字は、中国語の字形の扱いと一緒に決める (まだ入れない)。
#        古いハングルの字母の組み合わせ (GSUB の ljmo・vjmo・tjmo) は引き継がない
#   vert-glyphs.txt = 縦書きで置き換える、cmap にない縦の字形 (vertical.py)。1 行に「字形の番号 タブ 名前 タブ 元のコードポイント (16 進)」。
#           元の字が日本語の組から作る字 (英字の組に入らない字) のものだけ。横の字形とほぼ同じ縦の字形 (ずれが vertical.SAME_SHAPE
#           より小さい。ふつうのかななど) は入れない (縦組みでも横の字形のまま。12-09 のあなたの「a」)
import sys
import unicodedata
from pathlib import Path

from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).parent))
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
jp = [chr(c) for c in sorted(cmap) if not 0x20 <= c <= 0x7E and unicodedata.category(chr(c)) not in ("Cc", "Cs") and c not in (0x0A, 0x0D)]
kr_cmap = TTFont(fonts / "NotoSansKR-Thin.otf", lazy=True).getBestCmap()
kr = [chr(c) for c in sorted(kr_cmap) if c not in cmap and "HANGUL" in unicodedata.name(chr(c), "")]
(out / "latin-chars.txt").write_text("".join(latin), encoding="utf-8")
(out / "kana-chars.txt").write_text("".join(kana), encoding="utf-8")
(out / "jp-chars.txt").write_text("".join(jp), encoding="utf-8")
(out / "kr-chars.txt").write_text("".join(kr), encoding="utf-8")
order = jp_font.getGlyphOrder()
vert = {name: (gid, code) for name, (gid, code) in vertical.unencoded(jp_font, {ord(c) for c in jp} - {ord(c) for c in latin}).items()
        if vertical.displacement(jp_font, cmap[code], order[gid]) >= vertical.SAME_SHAPE}
(out / "vert-glyphs.txt").write_text("".join(f"{gid}\t{name}\t{code:04X}\n" for name, (gid, code) in sorted(vert.items(), key=lambda v: v[1][1])),
                                     encoding="utf-8")
print(f"latin {len(latin)}, kana {len(kana)}, jp {len(jp)}, kr {len(kr)}, vertical glyphs {len(vert)}")

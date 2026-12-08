# フォントに入れる文字を書き出す:
#   latin = Noto Sans Thin から作る字。表示できる ASCII の 95 字と、
#           - Noto Sans Thin の cmap にあるラテン・ギリシャ・キリル文字 (Unicode の名前に LATIN・GREEK・CYRILLIC を含む字。2,026 字。
#             Noto Sans JP にもある字は、こちらが勝つ。12-09 のあなたの「a」)
#           - Noto Sans Thin の cmap にあって Noto Sans JP Thin にない、ほかの字 (記号・句読点・修飾文字・結合文字の区画など。空白と
#             制御の字は除く。698 字。12-09 のあなたの「3: a」。Noto Sans JP にもある記号 (“ ” … × など 101 字) は日本語の側のまま)
#   kana = ひらがな・カタカナと、かなの文で使う記号 (試作の見本と、許容を比べる見本に使う)
#   jp = Noto Sans JP Thin の cmap にある字のうち、制御文字と ASCII を除いた全部
import sys
import unicodedata
from pathlib import Path

from fontTools.ttLib import TTFont

out = Path(sys.argv[1])
fonts = Path(sys.argv[2])
SCRIPTS = ("LATIN", "GREEK", "CYRILLIC")
SKIPPED = ("Cc", "Cf", "Cs", "Zs", "Zl", "Zp")  # 制御・書式の字と空白 (足す字から除く)
latin_cmap = TTFont(fonts / "NotoSans-Thin.ttf", lazy=True).getBestCmap()
cmap = TTFont(fonts / "NotoSansJP-Thin.otf", lazy=True).getBestCmap()


def wanted(code: int) -> bool:
    name = unicodedata.name(chr(code), "")
    if any(s in name for s in SCRIPTS):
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
(out / "latin-chars.txt").write_text("".join(latin), encoding="utf-8")
(out / "kana-chars.txt").write_text("".join(kana), encoding="utf-8")
(out / "jp-chars.txt").write_text("".join(jp), encoding="utf-8")
print(f"latin {len(latin)}, kana {len(kana)}, jp {len(jp)}")

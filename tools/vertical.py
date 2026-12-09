# 縦書き: Noto Sans JP の GSUB の vert・vrt2 (縦組みで、横の字形を縦の字形に置き換える) を読む。
# charsets.py が縦の字形の一覧 (build/vert-glyphs.txt) を書くのと、build_font.py が GSUB・vmtx を作るのに使う。
# 縦の字形は 2 種類: cmap にある字 (︑ ︒ ﹁ などの縦の表示形。フォントにもう入っている) と、cmap にない字形 (右上に寄せた小書きのかな・
# 回して描き直した ー 〜・並びを変えた組文字など)。cmap にない字形は「元の字の名前 + .vert」(uni3041.vert) の名前で入れる。
# Noto には縦組み用に少し描き直したふつうのかなもあるが、横の字形とほぼ同じなので入れない (SAME_SHAPE)。
# 2〜3 の字が 1 つの縦の字形を分け合うとき (〝 〟 など) は、コードポイントのいちばん小さい字の名前を付ける
import math

import numpy as np
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

FEATURES = ("vert", "vrt2")
# 縦の字形のうち、横の字形とのずれ (displacement) がこれより小さいもの (ふつうのかな・ゝ ヽ ゞ ヾ・〆 の 158 個。Noto では数単位〜50 ずらして
# 少し描き直した形) は入れず、縦組みでも横の字形のままにする。線にすると、描き直しの差より単純化で角が動く差のほうが大きくなり、同じ字が
# 横組みと違う折れ線になるため (12-09 のあなたの「a」)。60 以上は 157 個 (小書きのかな・組文字・ー 〜 ：・括弧など。ほとんど 100 以上)
SAME_SHAPE = 60


class _Outline(BasePen):
    """輪郭を点の並びにする (直線は 6 単位ごと・曲線は 8 つに分けて)"""

    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.points = []
        self.last = (0, 0)

    def _moveTo(self, p):
        self.points.append(p)
        self.last = p

    def _lineTo(self, p):
        n = max(1, int(math.dist(self.last, p) / 6))
        self.points += [(self.last[0] + (p[0] - self.last[0]) * i / n, self.last[1] + (p[1] - self.last[1]) * i / n) for i in range(1, n + 1)]
        self.last = p

    def _curveToOne(self, a, b, c):
        p0 = self.last
        for i in range(1, 9):
            u = i / 8
            v = 1 - u
            self.points.append((v ** 3 * p0[0] + 3 * v * v * u * a[0] + 3 * v * u * u * b[0] + u ** 3 * c[0],
                                v ** 3 * p0[1] + 3 * v * v * u * a[1] + 3 * v * u * u * b[1] + u ** 3 * c[1]))
        self.last = c

    def _closePath(self):
        pass


def displacement(font: TTFont, a: str, b: str) -> float:
    """字形 a と b の輪郭を、そろえずに重ねたときに、いちばん離れる所の距離 (ハウスドルフ距離。フォントの単位)"""
    glyphs = font.getGlyphSet()
    outlines = []
    for name in (a, b):
        pen = _Outline(glyphs)
        glyphs[name].draw(pen)
        outlines.append(np.array(pen.points, dtype=float))
    p, q = outlines
    if len(p) == 0 or len(q) == 0:
        return math.inf
    d = np.sqrt(((p[:, None, :] - q[None, :, :]) ** 2).sum(axis=2))
    return float(max(d.min(axis=1).max(), d.min(axis=0).max()))


def substitutions(font: TTFont) -> dict:
    """{feature: {元の字形の名前: 縦の字形の名前}} (font の名前で)"""
    table = font["GSUB"].table
    result = {tag: {} for tag in FEATURES}
    for record in table.FeatureList.FeatureRecord:
        if record.FeatureTag not in FEATURES:
            continue
        for index in record.Feature.LookupListIndex:
            for sub in table.LookupList.Lookup[index].SubTable:
                sub = getattr(sub, "ExtSubTable", sub)
                result[record.FeatureTag].update(getattr(sub, "mapping", {}))
    return result


def vertical_name(code: int) -> str:
    """cmap にない縦の字形の、このフォントでの名前"""
    return (f"uni{code:04X}" if code <= 0xFFFF else f"u{code:05X}") + ".vert"


def source_code(name: str) -> int:
    """vertical_name の名前の、元のコードポイント"""
    stem = name.split(".")[0]
    return int(stem[3:] if stem.startswith("uni") else stem[1:], 16)


def pairs(font: TTFont, sources) -> dict:
    """{feature: {元のコードポイント: 縦の字形}}。縦の字形は、cmap にある字ならそのコードポイント (int)、ない字形なら vertical_name の名前 (str)。
    sources: 元にしてよいコードポイント (このフォントで、日本語の組から作る字)。cmap にある縦の字もこの中にあるものだけ"""
    cmap = font.getBestCmap()
    code_of = {}
    for code in sorted(cmap):
        code_of.setdefault(cmap[code], code)
    sources = set(sources)
    named = {}  # font の縦の字形の名前 → このフォントの名前 (cmap にない字形)
    result = {}
    for tag, mapping in substitutions(font).items():
        chosen = {}
        for code in sorted(sources):
            target = mapping.get(cmap.get(code))
            if target is None:
                continue
            if target in code_of:
                if code_of[target] in sources:
                    chosen[code] = code_of[target]
                continue
            chosen[code] = named.setdefault(target, vertical_name(code))
        result[tag] = chosen
    return result


def unencoded(font: TTFont, sources) -> dict:
    """cmap にない縦の字形: {このフォントでの名前: (font の字形の番号, 元のコードポイント)}"""
    order = {name: gid for gid, name in enumerate(font.getGlyphOrder())}
    cmap = font.getBestCmap()
    mappings = substitutions(font)
    result = {}
    for tag, chosen in pairs(font, sources).items():
        mapping = mappings[tag]
        for code, target in chosen.items():
            if isinstance(target, str) and target not in result:
                result[target] = (order[mapping[cmap[code]]], code)
    return result

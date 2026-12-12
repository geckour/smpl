# 線の文字の可変フォントの、間の太さの形を確かめる: 可変フォントを wght で切り出した字形 (重なりを残したまま) の点が、
# 型 (build_font.py の stroke_templates) をその太さで置いた点と、どれだけずれるかを、線の字すべてで測る
# (型は太さに比例して動く点でできているので、型の間を補間した形は、その太さで作った形とそろうはず。ずれは丸めの 1 単位ほど)。
# Noto の字形のまま入れた字 (と、その縦の字形) は外す。縦書きの字形 (<地域>vert.txt。cmap にない) も、字の名前で見る。
# 使い方: python3 -I tools/check_variable.py build 'smplJP[wght].ttf' 350 550
#   [--sets=latin,sc,scvert] [--noto-list=tools/noto-glyphs-sc.txt]: ファミリーの組 (組み立ての --sets と同じ順) と塗りの字の一覧 (既定は日本語のもの)
import sys
from multiprocessing import Pool
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

sys.path.insert(0, str(Path(__file__).parent))
import build_font as bf  # noqa: E402

LIMIT = 1.5  # これより大きくずれる点がある字を挙げる (フォントの単位)


def width_at(weight: float) -> float:
    """wght の値での線の太さ (型の間は、まっすぐに補間)"""
    stops = sorted(bf.WEIGHTS.values())
    for (w0, s0), (w1, s1) in zip(stops, stops[1:]):
        if w0 <= weight <= w1:
            return s0 + (s1 - s0) * (weight - w0) / (w1 - w0)
    raise ValueError(weight)


def shift_at(weight: float, proportional: bool, advance: float) -> float:
    """wght の値での字のずらし: 型ごとのずらし (build_font.extra_advance の半分) を、型の間はまっすぐに補間 (可変フォントと同じ。12-11 から。
    送り幅が負にならない所で止める字形 (Thin のグルムキーの 2 つとカンナダの 1 つ) は、太さの式からは出せないため)"""
    stops = sorted(bf.WEIGHTS.values())
    for (w0, s0), (w1, s1) in zip(stops, stops[1:]):
        if w0 <= weight <= w1:
            h0, h1 = (bf.extra_advance(s, proportional, advance) // 2 for s in (s0, s1))
            return h0 + (h1 - h0) * (weight - w0) / (w1 - w0)
    raise ValueError(weight)


def deviation(task):
    code, polylines, shift, coordinates, width, ends = task
    # 横線でつながる文字 (ベンガル文字・デーヴァナーガリー・グルムキー文字。12-10 から) の延ばす横線の端も、組み立てと同じく型の上で延ばす
    expected = [p for contour in bf.evaluate(bf.extend_ends(bf.stroke_templates(polylines), ends), width / 2, shift) for p in contour]
    if len(expected) != len(coordinates):
        return code, float("inf")
    return code, max((max(abs(x - ex), abs(y - ey)) for (x, y), (ex, ey) in zip(coordinates, expected)), default=0.0)


def main():
    argv, sets, noto_list = bf.check_options(sys.argv[1:])
    base, font_name, weights = Path(argv[0]), argv[1], [float(w) for w in argv[2:]]
    glyphs = {}
    for name in sets:
        if (base / f"{name}.txt").exists():
            glyphs.update(bf.read_set(base, name))
    bf.match_nbsp(glyphs)  # U+00A0 は空白と同じ送り幅 (build_font と同じ。12-12 から)
    glyphs.pop(bf.DOTTED_CIRCLE, None)  # ◌ は中心線から作らず、元の Noto の点の位置に菱形の枠線を置く (build_font.ring_values。12-12 から)
    noto = bf.filled_codes(noto_list)  # Noto の字形のまま入れた字 (noto-glyphs-jp.txt (または --noto-list) と noto-latin-glyphs.txt)
    variable = TTFont(base / font_name)
    for weight in weights:
        font = instancer.instantiateVariableFont(variable, {"wght": weight}, inplace=False)
        names, glyf = set(font.getGlyphOrder()), font["glyf"]
        width = width_at(weight)
        tasks = []
        for code, (advance, polylines, proportional) in glyphs.items():
            if bf.source_of(code) in noto or bf.glyph_name(code) not in names or not polylines:
                continue
            coordinates, _, _ = glyf[bf.glyph_name(code)].getCoordinates(glyf)
            tasks.append((code, polylines, shift_at(weight, proportional, advance), [tuple(p) for p in coordinates], width, bf.HEADLINE_ENDS.get(code, ())))
        with Pool() as pool:
            results = pool.map(deviation, tasks, chunksize=64)
        bad = sorted([r for r in results if r[1] > LIMIT], key=lambda r: -r[1])
        print(f"wght {weight:g} (stroke {width:g}): checked {len(results)} glyphs; max deviation {max(r[1] for r in results):.2f}; over {LIMIT}: {len(bad)}")
        print(" ".join(f"{bf.label(c)}:{d:.1f}" for c, d in bad[:40]))


if __name__ == "__main__":
    main()

# 英字の記号の位置合わせ (GPOS の mark・mkmk) の検査: 土台の字と記号の組ごとに「土台のアンカー - 記号のアンカー」を求め、元の Noto Sans Thin
# の値に、字のずらし分の差を足したものと同じかを見る。英字は太さに応じて送り幅を足し、字を右へ (足した分の半分) ずらしているので、
# アンカーも同じだけずれていないと、記号が左に寄る (Regular で 17・Bold で 37 単位)。ずらし分は「フォントの送り幅 - 中心線のデータの
# 送り幅」の半分 (中心線のデータは build/latin.txt と、あれば英字の記号の組の latinshared.txt)。記号を土台に付ける・合字に付ける (最初の部分)・記号に付ける、の 3 つを見る。
# 各サブテーブルの記号の組 (class) は、コードポイントのいちばん小さい記号で代表させる。可変フォントは instance_font.py で切り出したものを渡す
# (切り出しの丸めで 1 単位ずれうる)。ずれが LIMIT 単位を超える組があれば、終了コード 1。
# 使い方: python3 -I tools/check_marks.py build smplJP-Regular.ttf …
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).parent))
import build_font as bf  # noqa: E402

REFERENCE = Path(__file__).parent.parent / "fonts" / "NotoSans-Thin.ttf"
FEATURES = ("mark", "mkmk")
LIMIT = 1  # 単位 (1 em = 1000)。可変フォントを切り出すときの丸め


SCRIPTS = ("latn", "grek", "cyrl")  # 英字の文が使う script。12-10 から、ほかの文字 (cher など) の mkmk にも英字の組の結合文字の組があり、
# そちらは元のフォントに合わせてアンカーを動かしてある (alphabets.shared_marks) ので、この 3 つの feature だけを見る


def offsets(font):
    """{(feature, 土台のコードポイント, 記号のコードポイント): (土台のアンカー - 記号のアンカー の x, y)}。SCRIPTS の LangSys が指す feature だけ"""
    code_of = {}
    for code, glyph in sorted(font.getBestCmap().items(), reverse=True):
        code_of[glyph] = code
    table = font["GPOS"].table
    used = set()
    for script in table.ScriptList.ScriptRecord:
        if script.ScriptTag in SCRIPTS:
            for langsys in [script.Script.DefaultLangSys] + [r.LangSys for r in script.Script.LangSysRecord]:
                if langsys is not None:
                    used |= set(langsys.FeatureIndex)
    result = {}
    for index, record in enumerate(table.FeatureList.FeatureRecord):
        if record.FeatureTag not in FEATURES or index not in used:
            continue
        for index in record.Feature.LookupListIndex:
            for sub in table.LookupList.Lookup[index].SubTable:
                sub = getattr(sub, "ExtSubTable", sub)
                if hasattr(sub, "MarkCoverage"):
                    marks, mark_records = sub.MarkCoverage.glyphs, sub.MarkArray.MarkRecord
                elif hasattr(sub, "Mark1Coverage"):
                    marks, mark_records = sub.Mark1Coverage.glyphs, sub.Mark1Array.MarkRecord
                else:
                    continue
                representative = {}  # 記号の組 → (コードポイント, 記号のアンカー)
                for glyph, mark in zip(marks, mark_records):
                    if glyph in code_of and (mark.Class not in representative or code_of[glyph] < representative[mark.Class][0]):
                        representative[mark.Class] = (code_of[glyph], mark.MarkAnchor)
                if hasattr(sub, "BaseCoverage"):
                    bases = [(g, r.BaseAnchor) for g, r in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord)]
                elif hasattr(sub, "LigatureCoverage"):
                    bases = [(g, a.ComponentRecord[0].LigatureAnchor) for g, a in zip(sub.LigatureCoverage.glyphs, sub.LigatureArray.LigatureAttach)]
                else:
                    bases = [(g, r.Mark2Anchor) for g, r in zip(sub.Mark2Coverage.glyphs, sub.Mark2Array.Mark2Record)]
                for glyph, anchors in bases:
                    if glyph not in code_of:
                        continue
                    for cls, (mark_code, mark_anchor) in representative.items():
                        anchor = anchors[cls]
                        if anchor is not None:
                            result[(record.FeatureTag, code_of[glyph], mark_code)] = (
                                anchor.XCoordinate - mark_anchor.XCoordinate, anchor.YCoordinate - mark_anchor.YCoordinate)
    return result


def main():
    base, names = Path(sys.argv[1]), sys.argv[2:]
    data = bf.read(base / "latin.txt", latin=True)  # 中心線のデータの送り幅 (フォントの単位)
    if (base / "latinshared.txt").exists():  # 英字の記号の組 (文字ごとのファミリーに入れる。12-10 から)
        data.update(bf.read(base / "latinshared.txt", latin=True))
    expected = offsets(TTFont(REFERENCE))
    failed = False
    for name in names:
        font = TTFont(base / name)
        cmap, hmtx = font.getBestCmap(), font["hmtx"]
        shift = lambda code: (hmtx[cmap[code]][0] - data[code][0]) / 2 if code in data and code in cmap else 0.0  # noqa: E731
        got = offsets(font)
        worst, bad, compared = 0.0, [], 0
        for key, (dx, dy) in got.items():
            if key not in expected:
                continue
            _, base_code, mark_code = key
            if base_code == bf.DOTTED_CIRCLE:  # ◌ のアンカーは、このフォントの ◌ の元の字形の大きさと位置に合わせて動かしてある (build_font.ring_move。12-12 から)
                continue
            ex, ey = expected[key]
            d = max(abs(dx - (ex + shift(base_code) - shift(mark_code))), abs(dy - ey))
            compared += 1
            worst = max(worst, d)
            if d > LIMIT:
                bad.append(f"{chr(base_code)}+U+{mark_code:04X}:{d:.0f}")
        missing = len([k for k in expected if k[1] in cmap and k[2] in cmap and k not in got and k[1] != bf.DOTTED_CIRCLE])
        rings = len([k for k in got if k[1] == bf.DOTTED_CIRCLE])
        failed |= bool(bad)
        print(f"{name}: compared {compared} base-mark pairs with Noto Sans Thin; max difference {worst:.1f}; over {LIMIT}: {len(bad)} "
              f"{' '.join(bad[:20])}; pairs of Noto Sans Thin missing here: {missing}; marks on the dotted circle: {rings}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()

# 線の文字の可変フォントから、好きな太さの固定のフォントを切り出す (重なりを除く)。
# 直線だけの字 (線の字) は Clipper で、曲線のある字 (Noto の字形のまま入れた字) は skia-pathops で重なりを除く (除けなければ、そのまま)。
# 可変フォントに対応しないアプリ向けに配る固定のフォントや、間の太さを verify_font.py で検査するときに使う。
# 使い方: python3 -I tools/instance_font.py 'build/smplJP[wght].ttf' 350 build/InstanceJP-350.ttf
import sys
from pathlib import Path

import pathops
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

sys.path.insert(0, str(Path(__file__).parent))
import build_font as bf  # noqa: E402


def without_overlaps(glyph, glyf):
    """重なりを除いた字形 (新しい Glyph)。輪郭が 1 つ以下なら None (そのまま)"""
    if glyph.numberOfContours <= 1:
        return None
    coordinates, ends, flags = glyph.getCoordinates(glyf)
    pen = TTGlyphPen(None)
    if all(flag & 1 for flag in flags):
        contours, start = [], 0
        for end in ends:
            contours.append([tuple(coordinates[k]) for k in range(start, end + 1)])
            start = end + 1
        for polygon in bf.union(contours):
            pen.moveTo(polygon[0])
            for point in polygon[1:]:
                pen.lineTo(point)
            pen.closePath()
        return pen.glyph()
    recording = RecordingPen()
    glyph.draw(recording, glyf)
    try:
        path = pathops.Path()
        recording.replay(path.getPen())
        path.simplify(fix_winding=True, keep_starting_points=False, clockwise=True)
        path.convertConicsToQuads(0.25)
        path.draw(Cu2QuPen(pen, max_err=1.0, reverse_direction=False))
        return pen.glyph()
    except pathops.PathOpsError:
        return None


def main():
    source, weight, out = Path(sys.argv[1]), float(sys.argv[2]), Path(sys.argv[3])
    variable = TTFont(source)
    # 元のファミリー名 (地域ごとのファミリーは「smpl SC」など。12-09)。名前のテーブルの 16 (なければ 1) から
    base_family = variable["name"].getDebugName(16) or variable["name"].getDebugName(1) or bf.FAMILY
    font = instancer.instantiateVariableFont(variable, {"wght": weight}, overlap=instancer.OverlapMode.KEEP_AND_DONT_SET_FLAGS)
    glyf = font["glyf"]
    for name in font.getGlyphOrder():
        cleaned = without_overlaps(glyf[name], glyf)
        if cleaned is not None:
            glyf[name] = cleaned
    # 名前: 型の太さならそのスタイルの名前、間の太さなら W<wght> を付けた別のファミリー
    style = next((s for s, (w, _) in bf.WEIGHTS.items() if w == weight), None)
    family = base_family if style else f"{base_family} W{weight:g}"
    style = style or "Regular"
    ps = f"{family.replace(' ', '')}-{style}"
    # Thin・Light は、名前の 1 番に太さを入れ、2 番を Regular にする (build_font.assemble と同じ。12-12 から)
    ribbi = style in ("Regular", "Bold")
    name = font["name"]
    name.removeNames(nameID=25)
    for name_id, value in ((1, family if ribbi else f"{family} {style}"), (2, style if ribbi else "Regular"), (3, f"{bf.VERSION};{ps}"),
                           (4, f"{family} {style}"), (6, ps), (16, family), (17, style)):
        name.setName(value, name_id, 3, 1, 0x409)
    font["OS/2"].usWeightClass = round(weight)
    font.save(out)
    print(f"wrote {out} (wght {weight:g}, {out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

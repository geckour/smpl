# 組み立てたフォント (線端が丸のもの) を、字ごとに検査する: フォントの字形を描いたものと、中心線を同じ太さ (端と角は丸) で
# 描いたものを比べ、食い違う点の多い字を挙げる (重なりを除く処理で、部品が打ち消し合ったり、欠けたりしていないか)。
# 字形は、FreeType を通さず、フォントの輪郭 (直線だけの多角形) を直接塗る (FreeType はヒンティングで横線を画素に寄せ、ずれて見えるため)。
# 線端が丸でないとき (flat・flat-miter) は、線の頂点のまわり (尖った角が届く、半径 = 太さ + 2 点) を比べず、線の本体だけを比べる
# (端の形とつなぎ目は、見本で目で見る)。Noto の字形のまま入れた字 (noto-glyphs-<地域>.txt・noto-latin-glyphs.txt) と、その縦の字形は外す。
# 縦書きの字形 (<地域>vert.txt。cmap にない) も、字の名前で見る
# 使い方: python3 -I tools/verify_font.py build smplJP-Regular.ttf 60 [round|flat|flat-miter]
#   [--sets=latin,sc,scvert] [--noto-list=tools/noto-glyphs-sc.txt]: ファミリーの組 (組み立ての --sets と同じ順) と塗りの字の一覧 (既定は日本語のもの)
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import build_font as bf  # noqa: E402

EM = 150  # 1 em の点の数
CW, CH = 260, 260  # 基線の下 600 単位まで (12-10 から。デーヴァナーガリーの下の記号 ॣ は −355 まで届き、220 では絵の下の端で切れて食い違いに数えた)
BX, BY = 70, 170  # 字の左の端の外 466 単位まで (12-10 から。タミルのフォントの ᳚ は送り幅 0 のまま −348 まで届き、30 では絵の左の端で切れた)
LIMIT = 10  # これより多く食い違う字を挙げる (点。縁の 2 点までのずれは数えない)
MIN_LINE = 3  # 線がこの点の数より細くなる太さ (Thin の 10 など。12-11 から) は、EM・CW・CH・BX・BY を整数倍して大きく描く (1.5 点では塗り方の違いを食い違いに数えた)
FONT = None
WIDTH = None
CAPS = None


def init(font_path, width, caps):
    global FONT, WIDTH, CAPS, EM, CW, CH, BX, BY
    font = TTFont(font_path)
    FONT = font["glyf"]
    WIDTH = width
    CAPS = caps
    k = max(1, math.ceil(MIN_LINE / (width * EM / bf.UPM)))
    EM, CW, CH, BX, BY = EM * k, CW * k, CH * k, BX * k, BY * k


def rasterized(code, width=CW, bx=BX, height=CH, by=BY):
    """フォントの字形を塗った絵 (幅 width 点・高さ height 点・原点は左から bx 点・上から by 点): 輪郭を面積の大きい順に、外側 (時計回り) は塗り、内側 (反時計回り) は抜く"""
    glyf = FONT
    glyph = glyf[bf.glyph_name(code)]
    image = Image.new("L", (width, height), 0)
    if glyph.numberOfContours <= 0:
        return image
    coordinates, ends, _ = glyph.getCoordinates(glyf)
    contours, start = [], 0
    for end in ends:
        contours.append([tuple(coordinates[k]) for k in range(start, end + 1)])
        start = end + 1
    def area(points):
        return sum(points[k - 1][0] * points[k][1] - points[k][0] * points[k - 1][1] for k in range(len(points))) / 2
    s = EM / bf.UPM
    draw = ImageDraw.Draw(image)
    for points in sorted(contours, key=lambda c: -abs(area(c))):
        draw.polygon([(bx + x * s, by - y * s) for x, y in points], fill=255 if area(points) < 0 else 0)
    return image


def check(item):
    code, (advance, polylines, proportional), ends = item
    if not polylines:
        return code, 0
    shift = bf.extra_advance(WIDTH, proportional, advance) // 2  # 組み立てと同じ
    s = EM / bf.UPM
    # 絵の幅: 字の右の端が CW に収まらない字は、その字の右の端まで広げる (12-11 から。マラヤーラム文字の ശ്ച の合字は送り幅 1,365 で、
    # 絵からはみ出した輪郭を塗ると絵の右の端の列が塗られ、食い違いに数えた。⸻ やタミルの ௵ も絵からはみ出し、はみ出した所は比べていなかった)
    glyph = FONT[bf.glyph_name(code)]
    right = max([x + shift + WIDTH for _, points in polylines for x, _ in points] + ([glyph.xMax + WIDTH] if glyph.numberOfContours > 0 else []))
    # 左も同じく、字の左の端が BX の余白に収まらない字は、余白をその字の左の端まで広げる (12-11 から。ミャンマー文字の下に付く形 fa_rpg.sub は
    # 送り幅 0 のまま原点の左 466 単位より外に出て、絵の左の端の列が塗られた)
    left = min([x + shift - WIDTH for _, points in polylines for x, _ in points] + ([glyph.xMin - WIDTH] if glyph.numberOfContours > 0 else []))
    bx = max(BX, int(-left * s) + 4)
    cw = max(CW, int(bx + right * s) + 4)
    # 上下も同じく、字の上の端・下の端が絵に収まらない字は、絵をその字の端まで広げる (12-11 から。アラビア文字の上に付く記号 U+08CC は
    # 基線の上 1,133 単位より高く、絵の上の端の行が塗られた)
    top = max([y + WIDTH for _, points in polylines for _, y in points] + ([glyph.yMax + WIDTH] if glyph.numberOfContours > 0 else []))
    bottom = min([y - WIDTH for _, points in polylines for _, y in points] + ([glyph.yMin - WIDTH] if glyph.numberOfContours > 0 else []))
    by = max(BY, int(top * s) + 4)
    ch = max(CH - BY + by, int(by - bottom * s) + 4)
    expected = Image.new("L", (cw, ch), 0)
    draw = ImageDraw.Draw(expected)
    r = WIDTH / 2 * s
    mask = Image.new("L", (cw, ch), 0)
    masking = ImageDraw.Draw(mask)
    reach = WIDTH * s + 2
    for closed, points in polylines:
        xy = [(bx + (x + shift) * s, by - y * s) for x, y in points]
        if closed:
            xy.append(xy[0])
        for k in range(len(xy) - 1):
            draw.line(xy[k:k + 2], fill=255, width=max(1, round(WIDTH * s)))
        for x, y in xy:
            if CAPS == "round":
                draw.ellipse((x - r, y - r, x + r, y + r), fill=255)
            else:
                masking.ellipse((x - reach, y - reach, x + reach, y + reach), fill=255)
    # 横線でつながる文字 (ベンガル文字・デーヴァナーガリー・グルムキー文字。12-10 から) の延ばす横線の端: 端から (ずらし + 太さの半分) だけ延ばした線も描く (build_font.extend_ends。
    # 延ばす長さが、頂点のまわりの比べない範囲を超えることがあるため)
    if CAPS == "flat-miter":
        for (px, py), (ux, uy), offset in ends:
            reach_out = offset + WIDTH / 2
            draw.line([(bx + (px + shift) * s, by - py * s), (bx + (px + shift + reach_out * ux) * s, by - (py + reach_out * uy) * s)],
                      fill=255, width=max(1, round(WIDTH * s)))
    actual = rasterized(code, cw, bx, ch, by)
    # 縁の 2 点までのずれ (描き方の違い・細い線の太さの丸め) は数えず、相手を 2 点太らせても外れる点 (欠け・穴・余計な形) だけを数える
    e, a = np.array(expected) > 127, np.array(actual) > 127
    near_e = np.array(expected.filter(ImageFilter.MaxFilter(5))) > 127
    near_a = np.array(actual.filter(ImageFilter.MaxFilter(5))) > 127
    outside = np.array(mask) == 0
    return code, int(((e & ~near_a) | (a & ~near_e))[outside].sum())


def main():
    argv, sets, noto_list = bf.check_options(sys.argv[1:])
    base, font_name, width = Path(argv[0]), argv[1], float(argv[2])
    caps = argv[3] if len(argv) > 3 else "flat-miter"
    glyphs = {}
    for name in sets:
        if (base / f"{name}.txt").exists():
            glyphs.update(bf.read_set(base, name))
    bf.match_nbsp(glyphs)  # U+00A0 は空白と同じ送り幅 (build_font と同じ。12-12 から)
    glyphs.pop(bf.DOTTED_CIRCLE, None)  # ◌ は中心線から作らず、元の Noto の点の位置に菱形の枠線を置く (build_font.ring_values。12-12 から)
    noto = bf.filled_codes(noto_list)  # Noto の字形のまま入れた字 (noto-glyphs-jp.txt (または --noto-list) と noto-latin-glyphs.txt)
    glyphs = {c: g for c, g in glyphs.items() if bf.source_of(c) not in noto}
    with Pool(initializer=init, initargs=(str(base / font_name), width, caps)) as pool:
        results = pool.map(check, [(c, g, bf.HEADLINE_ENDS.get(c, ())) for c, g in glyphs.items()], chunksize=128)
    bad = sorted([r for r in results if r[1] > LIMIT], key=lambda r: -r[1])
    print(f"{font_name}: checked {len(results)} glyphs; more than {LIMIT} points differ: {len(bad)}")
    print(" ".join(f"{bf.label(c)}:{n}" for c, n in bad[:40]))


if __name__ == "__main__":
    main()

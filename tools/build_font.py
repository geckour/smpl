# 線の文字のフォント: glyphs.sh が書き出した中心線を、一定の太さに太らせて輪郭にし、TrueType のフォントにする。
# 太さを変えて 3 つのウェイトを作る (重なりを除く)。--variable を付けると、同じ 3 つを型にした可変フォント (重なりを残す) も作る。
# 使い方: ~/.venvs/plabo/bin/python -I tools/build_font.py build [--sets latin,jp] [--caps round|flat|flat-miter]
#         [--only <字のファイル>] [--name <ファイル名の頭>] [--weights Light,Regular,Bold] [--noto <Noto Sans JP の可変フォント>] [--variable]
#   --sets: 読むデータ (build/<名前>.txt)。latin は英字 (送り幅を太さに合わせて広げる)、ほかは日本語のフォントから
#           (全角・半角の幅の字は送り幅を変えない)。同じ字は、前に書いたものが勝つ
#   --caps: 線端。flat-miter = 平ら・角は尖らせる (既定。12-08 のあなたの「1: c」)。flat = 平ら・角は丸。round = 丸 (角も丸)。
#           平らにするのは、ほかの線とつながらない端だけで、ほかの線と端が重なる所 (中心線が交わりで分かれた所) は、flat では円で、
#           flat-miter では外側の角を尖らせて埋める (junction_templates)
#   --noto-latin: 同じく、英字の組の塗りの記号 (noto-latin-glyphs.txt) を、Noto Sans の可変フォントから (12-09 から。ウェイトは「l」と「-」で測る)
#   --noto: 中心線では表せない塗りの字 (tools/noto-glyphs.txt) を、Noto Sans JP の可変フォントから、線の太さに合う
#           ウェイトの字形のまま入れる (filled.py が一覧を書く)。--noto-list で一覧のファイルを変えられる
#   --variable: 可変フォント <名前>[wght].ttf も作る (flat-miter だけ。12-08 のあなたの「どちらもおすすめの方向で」)。軸は wght 300〜700 で、
#           Light (300)・Regular (400、既定)・Bold (700) の 3 つを型にする。型は <出力>/masters/ に書く
#   --kern: 英字の元のフォント (fonts/NotoSans-Thin.ttf) の GPOS の kern を、英字の組の字の分だけ引き継ぐ
#           (12-09 のあなたの「a」)。英字の送り幅は左右に同じだけ足すので、値はそのまま使う。GDEF (マークを除いて数える仕組み) も一緒に
#
# flat-miter の輪郭 (stroke_templates) は、どの点も「中心線の点 + 太さの半分 × 決まった向き」で、太さに比例して動く。なので、
# 太さの違う型どうしで点の数と並びがそろい、間の太さも型の間を補間してぴったり求まる (可変フォントの型にそのまま使える)。
# 輪郭は、線 1 本ごと (曲がり角の内側が折り返す所では分ける)・分けた所の外側の角・端が重なる所の角の埋め、の重なり合う集まりで、
# 固定の太さのフォントでは Clipper で重なりを除き、可変フォントでは重なりを残す (OVERLAP_SIMPLE の印を付ける)
import argparse
import io
import math
from multiprocessing import Pool
from pathlib import Path

import pathops
import pyclipper
from fontTools import subset, varLib
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.fontBuilder import FontBuilder
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import flagOverlapSimple

DATA_UNITS = 200  # 中心線のデータの目盛り (1 em)
UPM = 1000
SCALE = UPM // DATA_UNITS
FAMILY = "Plabo Line Draft"  # 試作の仮の名前 (Noto・Source・Google を名前に使わない)
VERSION = "Version 0.500; prototype"
ASCENT, DESCENT = 1100, -300
# スタイルの名前 → (usWeightClass = 可変フォントの wght の値, 線の太さ (1 em = 1000))
WEIGHTS = {"Light": (300, 30), "Regular": (400, 60), "Bold": (700, 100)}
DEFAULT_STYLE = "Regular"  # 可変フォントの既定の型
HALF_MAX = max(width for _, width in WEIGHTS.values()) / 2  # 曲がり角の内側が折り返すかを、いちばん太い型の太さの半分で見る
MITER_LIMIT = 2.0  # 尖らせる角の、頂点から先までの長さの上限 (太さの半分の倍数)。超えたら四角く切る (Clipper の JT_MITER と同じ)
THIN_STEM = 26  # 元の Noto Sans Thin の縦線の太さ ('l' の幅)。英字は、線を太らせた分 (太さ - これ) を左右に足す
COPYRIGHT = (
    "Copyright 2022 The Noto Project Authors (https://github.com/notofonts/latin-greek-cyrillic). "
    "Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'."
)
LICENSE = "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org"
LICENSE_URL = "https://openfontlicense.org"
PRECISION = 8  # Clipper に渡す座標の倍率 (整数で計算するので、細かく)
ARC_TOLERANCE = 0.5  # 丸い所を折れ線で近づけるときの、ずれの上限 (フォントの単位)
NOTDEF = [(True, [(100, 0), (500, 0), (500, 700), (100, 700)])]


def read(path: Path, latin: bool):
    """コードポイント → (送り幅, [(閉じているか, 点の並び)], 送り幅を太さに合わせて広げるか)。単位はフォントの単位 (UPM)"""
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
        # 幅 0 の字 (結合文字) は広げない (12-09 まで広げていて、前の字との間が空いた)
        glyphs[int(code, 16)] = (advance, polylines, advance > 0 and (latin or advance not in (UPM, UPM // 2)))
    return glyphs


def extra_advance(width: float, proportional: bool) -> int:
    """英字などの、線を太らせた分の送り幅の足し (左右に半分ずつ)。太さに比例する (30・60・100 → 4・34・74)"""
    return max(0, round(width - THIN_STEM)) if proportional else 0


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


def outline(polylines, width: float, caps: str):
    """中心線を太さ width で太らせ、重なりを除いた輪郭 (多角形の並び。フォントの単位。外側が時計回り)。
    flat-miter は型 (stroke_templates) から。round・flat は Clipper で太らせる (比べる見本のためだけに残している)"""
    if caps == "flat-miter":
        return union(evaluate(stroke_templates(polylines), width / 2))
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
    polylines, width, caps, shift = task
    if not polylines:
        return []
    moved = [(closed, [(x + shift, y) for x, y in points]) for closed, points in polylines]
    return _ops(outline(moved, width, caps))


def master_recorded(task):
    """並列の仕事 1 つ: 1 字の、可変フォントの型ごとの輪郭 (重なりを残す。点の数と並びは型どうしでそろう)。placements: [(太さの半分, 英字の左の足し)]"""
    polylines, placements = task
    templates = stroke_templates(polylines)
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
    """Noto の字形 (部品を分解したもの): コードポイント → (送り幅, ペンの操作の並び)。
    overlaps が偽なら重なりを除く (失敗したら、そのまま)。真なら元の輪郭のまま (可変フォントの型。ウェイトが違っても点の並びがそろう)"""
    cmap = font.getBestCmap()
    glyphs = font.getGlyphSet(location={"wght": weight})
    result = {}
    for code in codes:
        if code not in cmap:
            continue
        glyph = glyphs[cmap[code]]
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


def kerning_source(path, codes) -> bytes:
    """英字の元のフォントを、codes の字と GPOS の kern (と GDEF) だけに絞ったもの (attach_kerning に渡す)。
    部品の字を引き込まないように、絞る前に輪郭 (glyf) を外す (このフォントの字は部品を持たない)"""
    font = TTFont(path)
    for tag in ("glyf", "loca"):
        del font[tag]
    options = subset.Options()
    options.layout_features = ["kern"]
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


def attach_kerning(font, source: bytes):
    """kerning_source の GDEF と GPOS を、字の名前をこのフォントの名前 (glyph_name) に付け替えて font に入れる。
    名前の付け替えは、GDEF・GPOS を読む前に字の並びの名前を替えておく形 (読むときに、字の番号から新しい名前が付く)"""
    kern = TTFont(io.BytesIO(source))
    renamed = {glyph: glyph_name(code) for code, glyph in kern.getBestCmap().items()}
    kern.setGlyphOrder([renamed.get(glyph, glyph) for glyph in kern.getGlyphOrder()])
    for tag in ("GDEF", "GPOS"):
        if tag in kern:
            font[tag] = kern[tag]


NOTO_LISTS = ("noto-glyphs.txt", "noto-latin-glyphs.txt")  # Noto の字形のまま入れる字の一覧 (日本語の組・英字の組)


def listed(path) -> list:
    """一覧のファイル (1 行 1 字。# で始まる行は飛ばす) のコードポイント"""
    return [ord(line[0]) for line in Path(path).read_text(encoding="utf-8").splitlines() if line and not line.startswith("#")]


def filled_codes() -> set:
    """Noto の字形のまま入れる字 (2 つの一覧の全部)。検査の道具が外すのに使う"""
    here = Path(__file__).parent
    return {c for name in NOTO_LISTS if (here / name).exists() for c in listed(here / name)}


def glyph_order(codes, kerning=None):
    """字の並び。カーニングを付けるときは、英字の組の字を元のフォントと同じ順で .notdef のすぐあとに置き、ほかの字はコードポイントの順。
    GPOS・GDEF の Coverage は元のフォントの字の番号の小さい順なので、このフォントの番号でも小さい順のままになる
    (12-09。コードポイントの順のままだと順が崩れ、fontTools が「Coverage is not sorted」と言って範囲の形で書き直していた)"""
    if kerning is None:
        return [".notdef"] + [glyph_name(c) for c in codes]
    source = TTFont(io.BytesIO(kerning))
    code_of = {glyph: code for code, glyph in source.getBestCmap().items()}
    present = set(codes)
    first = [code_of[g] for g in source.getGlyphOrder() if g in code_of and code_of[g] in present]
    placed = set(first)
    return [".notdef"] + [glyph_name(c) for c in first + [c for c in codes if c not in placed]]


def glyph_name(code: int) -> str:
    if code == 0x20:
        return "space"
    return f"uni{code:04X}" if code <= 0xFFFF else f"u{code:05X}"


def family_name(caps: str) -> str:
    return FAMILY if caps == "flat-miter" else f"{FAMILY} {caps.title().replace('-', ' ')}"


def assemble(codes, values, advances, style: str, family: str, out: Path, overlaps=False, y_range=None, kerning=None, attach=True):
    """ペンの操作の並びと送り幅から、TrueType のフォントを書く。overlaps: 可変フォントの型 (閉じる点を落とさず、点の並びを保つ)。
    y_range: 字形の高さの範囲 (usWinAscent・usWinDescent に使う。型どうしでそろえるときに渡す)。kerning: kerning_source の結果
    (字の並びを決め、attach なら GPOS・GDEF も入れる。可変フォントの型は、並びだけそろえて、入れるのは組み立てたあと)"""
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
    fb.setupCharacterMap({c: names[c] for c in codes})
    fb.setupGlyf(glyf)
    glyf_table = fb.font["glyf"]
    metrics = {}
    for name in order:
        g = glyf_table[name]
        g.recalcBounds(glyf_table)
        metrics[name] = (advances[name], getattr(g, "xMin", 0))
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ASCENT, descent=DESCENT, lineGap=0)
    fb.setupNameTable({
        "copyright": COPYRIGHT,
        "familyName": family,
        "styleName": style if style in ("Regular", "Bold") else "Regular",
        "uniqueFontIdentifier": f"{VERSION};{family.replace(' ', '')}-{style}",
        "fullName": f"{family} {style}",
        "version": VERSION,
        "psName": f"{family.replace(' ', '')}-{style}",
        "licenseDescription": LICENSE,
        "licenseInfoURL": LICENSE_URL,
        "typographicFamily": family,
        "typographicSubfamily": style,
    })
    if y_range is None:
        y_range = (min(getattr(glyf_table[n], "yMin", 0) for n in order), max(getattr(glyf_table[n], "yMax", 0) for n in order))
    selection = (1 << 7) | ((1 << 5) if style == "Bold" else (1 << 6) if style == "Regular" else 0)
    fb.setupOS2(
        version=4, usWeightClass=weight_class, fsSelection=selection, achVendID="NONE",
        sTypoAscender=ASCENT, sTypoDescender=DESCENT, sTypoLineGap=0,
        usWinAscent=max(ASCENT, y_range[1]), usWinDescent=max(-DESCENT, -y_range[0]),
        sxHeight=536, sCapHeight=714,  # Noto Sans の x の高さと大文字の高さ
    )
    fb.font["OS/2"].recalcUnicodeRanges(fb.font)
    fb.setupPost()
    fb.font["head"].macStyle = 1 if style == "Bold" else 0
    if kerning is not None and attach:
        attach_kerning(fb.font, kerning)
    fb.save(out)
    return out


def build(glyphs, style: str, caps: str, out: Path, pool, noto=None, kerning=None):
    """固定の太さのフォント 1 つ (重なりを除く)。noto: Noto の字形のまま入れる字 (コードポイント → (送り幅, ペンの操作の並び))"""
    noto = noto or {}
    width = WEIGHTS[style][1]
    codes = sorted(set(glyphs) | set(noto))
    lines = [c for c in codes if c not in noto]
    extras = {c: extra_advance(width, glyphs[c][2]) for c in lines}
    tasks = [(NOTDEF, width, caps, 0)] + [(glyphs[c][1], width, caps, extras[c] // 2) for c in lines]
    results = pool.map(recorded, tasks, chunksize=64)
    values = {".notdef": results[0], **{glyph_name(c): v for c, v in zip(lines, results[1:])}, **{glyph_name(c): noto[c][1] for c in noto}}
    advances = {".notdef": 600, **{glyph_name(c): glyphs[c][0] + extras[c] for c in lines}, **{glyph_name(c): noto[c][0] for c in noto}}
    return assemble(codes, values, advances, style, family_name(caps), out, kerning=kerning)


def build_variable(glyphs, out: Path, masters_dir: Path, pool, notos, kerning=None):
    """可変フォント (軸 wght。WEIGHTS の 3 つを型にし、DEFAULT_STYLE が既定)。notos: スタイルごとの Noto の字形 (重なりを残したもの)"""
    styles = list(WEIGHTS)
    codes = sorted(set(glyphs) | set(notos[0]))
    lines = [c for c in codes if c not in notos[0]]
    placements = lambda proportional: [(WEIGHTS[s][1] / 2, extra_advance(WEIGHTS[s][1], proportional) // 2) for s in styles]  # noqa: E731
    tasks = [(NOTDEF, placements(False))] + [(glyphs[c][1], placements(glyphs[c][2])) for c in lines]
    results = pool.map(master_recorded, tasks, chunksize=64)
    # 字形の高さの範囲は、型どうしでそろえる (usWinAscent・usWinDescent が太さで変わらないように)
    ys = [p[1] for result in results for ops in result for _, operands in ops for p in operands if p is not None]
    ys += [p[1] for noto in notos for _, ops in noto.values() for _, operands in ops for p in operands if p is not None]
    y_range = (min(ys), max(ys))
    masters_dir.mkdir(parents=True, exist_ok=True)
    document = DesignSpaceDocument()
    document.addAxisDescriptor(name="Weight", tag="wght", minimum=min(w for w, _ in WEIGHTS.values()),
                               default=WEIGHTS[DEFAULT_STYLE][0], maximum=max(w for w, _ in WEIGHTS.values()))
    for i, style in enumerate(styles):
        noto = notos[i]
        values = {".notdef": results[0][i], **{glyph_name(c): r[i] for c, r in zip(lines, results[1:])}, **{glyph_name(c): noto[c][1] for c in noto}}
        advances = {".notdef": 600, **{glyph_name(c): glyphs[c][0] + extra_advance(WEIGHTS[style][1], glyphs[c][2]) for c in lines},
                    **{glyph_name(c): noto[c][0] for c in noto}}
        path = assemble(codes, values, advances, style, FAMILY, masters_dir / f"{out.stem.split('[')[0]}-{style}.ttf", overlaps=True, y_range=y_range,
                        kerning=kerning, attach=False)
        document.addSourceDescriptor(path=str(path), location={"Weight": WEIGHTS[style][0]}, styleName=style, familyName=FAMILY)
        document.addInstanceDescriptor(familyName=FAMILY, styleName=style, location={"Weight": WEIGHTS[style][0]})
    font, _, _ = varLib.build(document)
    # 輪郭が重なったままなので、macOS などが重なりを正しく塗るように、輪郭のある字すべてに OVERLAP_SIMPLE の印を付ける
    glyf = font["glyf"]
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        if glyph.numberOfContours > 0:
            glyph.flags[0] |= flagOverlapSimple
    buildStatTable(font, [{"tag": "wght", "name": "Weight", "values": [
        {"value": WEIGHTS[s][0], "name": s, **({"flags": 0x2} if s == DEFAULT_STYLE else {})} for s in styles]}])
    font["name"].setName(FAMILY.replace(" ", ""), 25, 3, 1, 0x409)  # 可変フォントの PostScript 名の頭
    if kerning is not None:
        attach_kerning(font, kerning)  # 太さで変わらないので、型には入れず、組み立てたあとに入れる
    font.save(out)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("base")
    parser.add_argument("--sets", default="latin,jp")
    parser.add_argument("--caps", default="flat-miter", choices=["round", "flat", "flat-miter"])
    parser.add_argument("--only")
    parser.add_argument("--name", default="PlaboLineDraft")
    parser.add_argument("--weights", default="Light,Regular,Bold")
    parser.add_argument("--noto", help="Noto Sans JP の可変フォント (fonts/NotoSansJP-VF.ttf)")
    parser.add_argument("--noto-list", default=str(Path(__file__).parent / NOTO_LISTS[0]))
    parser.add_argument("--noto-latin", help="Noto Sans の可変フォント (fonts/NotoSans-VF.ttf)。英字の組の塗りの記号に")
    parser.add_argument("--noto-latin-list", default=str(Path(__file__).parent / NOTO_LISTS[1]))
    parser.add_argument("--variable", action="store_true", help="可変フォント <名前>[wght].ttf も作る (flat-miter だけ)")
    parser.add_argument("--kern", help="カーニングを引き継ぐ英字の元のフォント (fonts/NotoSans-Thin.ttf)")
    args = parser.parse_args()
    base = Path(args.base)
    glyphs, latin_codes = {}, set()
    for name in reversed(args.sets.split(",")):
        data = read(base / f"{name}.txt", latin=name.startswith("latin"))
        glyphs.update(data)
        if name.startswith("latin"):
            latin_codes |= set(data)
    wanted = None
    if args.only:
        wanted = {ord(c) for c in Path(args.only).read_text(encoding="utf-8") if c not in "\r\n"}
        glyphs = {c: g for c, g in glyphs.items() if c in wanted}
    # Noto の字形のまま入れる字の元: (名前, 可変フォント, コードポイント, ウェイトを測る縦線と横線)。日本語の組は Noto Sans JP、英字の組は Noto Sans
    sources = []
    for name, path, list_path, stems in (("Noto Sans JP", args.noto, args.noto_list, ("丨", "一")),
                                          ("Noto Sans", args.noto_latin, args.noto_latin_list, ("l", "-"))):
        if path:
            codes = listed(list_path)
            if wanted is not None:
                codes = [c for c in codes if c in wanted]
            sources.append((name, TTFont(path), codes, stems))
    noto_codes = [c for _, _, codes, _ in sources for c in codes]
    weights = [{style: noto_weight(font, WEIGHTS[style][1], stems) for style in WEIGHTS} for _, font, _, stems in sources]

    def notos_for(style, overlaps=False):
        merged = {}
        for (_, font, codes, _), weight in zip(sources, weights):
            merged.update(noto_glyphs(font, codes, weight[style], overlaps=overlaps))
        return merged

    kerning, kern_note = None, ""
    if args.kern:
        # 英字の組から入れた字 (Noto の字形のまま入れる字は除く) だけを、カーニングの相手にする
        kern_codes = sorted(c for c in latin_codes if c in glyphs and c not in set(noto_codes))
        kerning = kerning_source(args.kern, kern_codes)
        kern_note = f", kerning for {len(kern_codes)} characters"
    with Pool() as pool:
        for style in args.weights.split(","):
            noto = notos_for(style)
            note = "".join(f", {len([c for c in codes if c in noto])} from {name} at weight {weight[style]}"
                           for (name, _, codes, _), weight in zip(sources, weights))
            note += kern_note
            out = build(glyphs, style, args.caps, base / f"{args.name}-{style}.ttf", pool, noto, kerning)
            print(f"wrote {out} ({len(set(glyphs) | set(noto))} characters, stroke {WEIGHTS[style][1]}, caps {args.caps}{note}, {out.stat().st_size // 1024} KB)", flush=True)
        if args.variable:
            if args.caps != "flat-miter":
                raise SystemExit("--variable needs --caps flat-miter")
            notos = [notos_for(style, overlaps=True) for style in WEIGHTS]
            out = build_variable(glyphs, base / f"{args.name}[wght].ttf", base / "masters", pool, notos, kerning)
            print(f"wrote {out} (wght {min(w for w, _ in WEIGHTS.values())}-{max(w for w, _ in WEIGHTS.values())}, masters {', '.join(WEIGHTS)}, {out.stat().st_size // 1024} KB)", flush=True)


if __name__ == "__main__":
    main()

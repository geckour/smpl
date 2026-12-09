# 字数の少ないアルファベット (alphabets.py) の GSUB・GPOS の検査: 同じ文を、元のフォント (fonts/NotoSans<文字>-Thin.ttf) と組み立てた
# フォントで HarfBuzz (hb-shape) に組ませて比べる (12-10。あなたの「どちらもおすすめの形で進めてください」= GSUB・GPOS を全部引き継ぐ)。
#   文: 文字ごとに、字だけ・字 + 記号 (その文字の記号と、引き継いだ英字の組の結合文字) の全部・字の全部の 2 字の並び (1 行に「a b a c a d …」)・
#       既定で入らない feature (ss01・case など) を入れた字の並び
#   見るもの: (1) 字形の並びと字の切れ目 (cluster) が同じか (元の字形の名前をこのフォントの名前に直して比べる)
#             (2) 送りの差が、字の送り幅の差と同じか (カーニングが同じか)
#             (3) 字の切れ目ごとに、土台の字から見た記号の位置が同じか。このフォントの字は送り幅を広げて右へずらし (ずらし分 = (送り幅 -
#                 中心線のデータの送り幅) / 2)、英字の組と重なる結合文字は元と形の位置がずれている (alphabets.shared_marks) ので、
#                 その分を足して比べる。ただし、元のフォントでもこのフォントでも付けていない記号 (どちらも dx・dy が 0。句読点の後ろの
#                 記号など。字の送りの後ろに置かれるだけで、このフォントでは送り幅を広げた分ずれる。英字の組の付かない記号と同じ) は良しとする
#   食い違いが LIMIT 単位を超える行があれば、終了コード 1
# 使い方: ~/.venvs/plabo/bin/python -I tools/check_layout.py build PlaboLineDraftJP-Regular.ttf …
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


def shape(font_path, lines, features=None):
    """lines を 1 行ずつ組んだ結果 (行ごとに [{g, cl, dx, dy, ax, ay}])"""
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False) as f:
        f.write("\n".join(lines) + "\n")
    command = ["hb-shape", "--output-format=json", f"--text-file={f.name}"] + ([f"--features={features}"] if features else []) + [str(font_path)]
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


def cases(source: TTFont, codes, shared):
    """[(文の行, feature)]"""
    marks = [c for c in list(codes) + list(shared) if unicodedata.category(chr(c)).startswith("M")]
    bases = [c for c in codes if not unicodedata.category(chr(c)).startswith("M")]
    lines = [chr(b) for b in bases] + [chr(b) + chr(m) for b in bases for m in marks]
    lines += ["".join(chr(a) + chr(b) for b in bases) for a in bases]
    result = [(lines, None)]
    tags = sorted({r.FeatureTag for r in source["GSUB"].table.FeatureList.FeatureRecord}) if "GSUB" in source else []
    for tag in tags:
        if tag not in DEFAULT_FEATURES:
            result.append((["".join(chr(b) for b in bases)], tag))
    return result


def main():
    base, names = Path(sys.argv[1]), sys.argv[2:]
    data = {**bf.read(base / "latin.txt", latin=True), **bf.read(base / "alphabets.txt", latin=True)}
    data_advance = {bf.glyph_name(key): value[0] for key, value in data.items()}
    reference = TTFont(FONTS / "NotoSans-Thin.ttf")
    latin_codes = {ord(c) for c in (base / "latin-chars.txt").read_text(encoding="utf-8")}
    scripts = []  # (文字の名前, 元のフォントのパス, 元のフォント, 名前の付け替え, 結合文字のずれ (このフォントの名前), 組む文)
    for name in alphabets.NAMES:
        path = alphabets.font_path(FONTS, name)
        source = TTFont(path)
        tag, cmap = alphabets.script_tag(source), source.getBestCmap()
        codes = [ord(c) for c in (base / f"alpha-{name.lower()}-chars.txt").read_text(encoding="utf-8")]
        shared = alphabets.shared_marks(source, reference, latin_codes)
        rename = {cmap[c]: bf.glyph_name(c) for c in codes + list(shared)}
        for line in (base / f"alpha-{name.lower()}-forms-glyphs.txt").read_text(encoding="utf-8").splitlines():
            ours = line.split("\t")[1]
            rename[ours[len(tag) + 1:]] = ours
        moves = {bf.glyph_name(c): delta for c, delta in shared.items()}
        expected = [(lines, features, shape(path, lines, features)) for lines, features in cases(source, codes, shared)]
        scripts.append((name, source, rename, moves, expected))
    failed = False
    for font_name in names:
        font = TTFont(base / font_name)
        hmtx = font["hmtx"]
        shift = {g: (hmtx[g][0] - data_advance[g]) / 2 for g in font.getGlyphOrder() if g in data_advance}
        report = []
        for name, source, rename, moves, expected in scripts:
            src_hmtx = source["hmtx"]
            sequence, advance, placement, glyph_count, examples = 0, 0, 0, 0, []
            for lines, features, src_runs in expected:
                runs = shape(base / font_name, lines, features)
                for text, src, got in zip(lines, src_runs, runs):
                    mapped = [rename.get(g["g"], "?" + g["g"]) for g in src]
                    if mapped != [g["g"] for g in got] or [g["cl"] for g in src] != [g["cl"] for g in got]:
                        sequence += 1
                        if len(examples) < 8:
                            examples.append(f"seq {text[:6]}{'+' + features if features else ''}: {mapped[:4]} vs {[g['g'] for g in got][:4]}")
                        continue
                    glyph_count += len(got)
                    src_pos, got_pos = positions(src), positions(got)
                    for s, g in zip(src, got):
                        if abs((g["ax"] - s["ax"]) - (hmtx[g["g"]][0] - src_hmtx[s["g"]][0])) > LIMIT:
                            advance += 1
                            if len(examples) < 8:
                                examples.append(f"advance {text[:6]}: {g['g']} {g['ax']} vs {s['ax']}")
                    clusters = {}
                    for i, s in enumerate(src):
                        clusters.setdefault(s["cl"], []).append(i)
                    for members in clusters.values():
                        b = next((i for i in members if src[i]["ax"] != 0), members[0])
                        offset = lambda i: (shift.get(got[i]["g"], 0) + moves.get(got[i]["g"], (0, 0))[0], moves.get(got[i]["g"], (0, 0))[1])  # noqa: E731
                        for i in members:
                            ox, oy = offset(i)
                            bx, by = offset(b)
                            dx = (got_pos[i][0] + ox - got_pos[b][0] - bx) - (src_pos[i][0] - src_pos[b][0])
                            dy = (got_pos[i][1] + oy - got_pos[b][1] - by) - (src_pos[i][1] - src_pos[b][1])
                            unattached = i != b and src[i]["ax"] == 0 and not (src[i]["dx"] or src[i]["dy"] or got[i]["dx"] or got[i]["dy"])
                            if max(abs(dx), abs(dy)) > LIMIT and not unattached:
                                placement += 1
                                if len(examples) < 8:
                                    examples.append(f"place {text[:6]}: {got[i]['g']} on {got[b]['g']} off by ({dx:.0f}, {dy:.0f})")
            lines_total = sum(len(lines) for lines, _, _ in expected)
            failed |= bool(sequence or advance or placement)
            report.append(f"{name} {lines_total} lines/{glyph_count} glyphs: sequence {sequence}, advance {advance}, placement {placement}"
                          + (" (" + "; ".join(examples) + ")" if examples else ""))
        print(f"{font_name}: " + " | ".join(report), flush=True)
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()

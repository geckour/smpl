# 線の文字のフォントに、ブラウザがウェブフォントを読み込むときの検査 (OTS) をかける
#   フォントごとに TTF のまま・WOFF・WOFF2 (fontTools で縮める) の 3 つを OTS に通し、通ったかと、OTS が戻したものの意味が元と同じか
#   (字の割り当て・名前・字形の点と曲線のフラグ・命令・可変の差分の数) を見る。違えば終了コード 1
#   重なりのフラグ (OVERLAP_SIMPLE) は別に数える。手元の OTS (ots-python 9.2.0) は WOFF2 を戻すときにフラグを戻さない (2026-12-08 に確認)。
#   フラグが消えても止めずに、数を書く (Mac の描画はフラグのあるなしで同じ。FreeType は交わりの数画素が少し明るくなる = notes/stroke-font.md)
#   BASE の表は、OTS が扱わずに落とす (元の Noto Sans JP の OTF と可変フォントでも同じ。2026-12-09 に確認)。落ちるのは見込みどおりとして止めず、書く。
#   縦書きの意味 (vmtx の縦の送りと上の余白・GSUB の vert と vrt2 の置き換え) も比べる
# 使い方: ~/.venvs/plabo/bin/python -I tools/check_ots.py build <フォント…>
#   (OTS は ~/.venvs/plabo に入れた opentype-sanitizer)
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import ots
from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).parent))
import vertical  # noqa: E402

FLAVORS = [None, "woff", "woff2"]
DROPPED = {"BASE"}  # OTS が扱わずに落とす表 (見込みどおり)


def _code(glyph):
    program = getattr(glyph, "program", None)
    return bytes(program.getBytecode()) if program is not None else b""


def _overlaps(font):
    glyf = font["glyf"]
    return sum(1 for g in font.getGlyphOrder() if glyf[g].numberOfContours > 0 and glyf[g].flags[0] & 0x40)


def compare(a, b):
    """意味の違いを並べる (重なりのフラグは見ない)"""
    problems = []
    if a.getBestCmap() != b.getBestCmap():
        problems.append("cmap mapping differs")
    names = lambda font: sorted((r.nameID, r.platformID, r.platEncID, r.langID, r.toUnicode()) for r in font["name"].names)
    if names(a) != names(b):
        problems.append(f"name records differ: dropped {sorted(set(names(a)) - set(names(b)))}")
    if set(a.keys()) - DROPPED != set(b.keys()) - DROPPED:
        problems.append(f"tables {sorted(a.keys())} -> {sorted(b.keys())}")
    if "vmtx" in a and ("vmtx" not in b or a["vmtx"].metrics != b["vmtx"].metrics):
        problems.append("vmtx differs")
    if "GSUB" in a and ("GSUB" not in b or vertical.substitutions(a) != vertical.substitutions(b)):
        problems.append("GSUB vert/vrt2 differs")
    if a.getGlyphOrder() != b.getGlyphOrder():
        problems.append("glyph order differs")
        return problems
    ga, gb = a["glyf"], b["glyf"]
    differing = []
    for g in a.getGlyphOrder():
        x, y = ga[g], gb[g]
        same = x.numberOfContours == y.numberOfContours
        if same and x.numberOfContours > 0:
            same = (list(x.coordinates) == list(y.coordinates) and list(x.endPtsOfContours) == list(y.endPtsOfContours)
                    and [f & 1 for f in x.flags] == [f & 1 for f in y.flags] and _code(x) == _code(y))
        elif same and x.numberOfContours < 0:
            same = [(c.glyphName, c.x, c.y) for c in x.components] == [(c.glyphName, c.x, c.y) for c in y.components]
        if not same:
            differing.append(g)
    if differing:
        problems.append(f"{len(differing)} glyphs differ, e.g. {differing[:5]}")
    if "gvar" in a and len(a["gvar"].variations) != len(b["gvar"].variations):
        problems.append(f"gvar variations {len(a['gvar'].variations)} -> {len(b['gvar'].variations)}")
    return problems


def check(source, flavor, tmp):
    """1 つの形で OTS に通して、(行, 通ったか) を返す"""
    label = flavor or "ttf"
    packed = source
    if flavor:
        packed = Path(tmp) / f"{source.stem}.{flavor}"
        font = TTFont(source)
        font.flavor = flavor
        font.save(packed)
    out = Path(tmp) / f"{source.stem}-{label}-sanitized.ttf"
    result = ots.sanitize(str(packed), str(out), capture_output=True, text=True)
    size = f"{packed.stat().st_size // 1024:,} KB"  # 1 KB = 1024 バイト (メモの大きさと同じ数え方)
    if result.returncode != 0:
        return f"{source.name} {label} ({size}): OTS rejected\n{result.stdout}{result.stderr}", False
    original, sanitized = TTFont(source), TTFont(out)
    problems = compare(original, sanitized)
    flags = f"overlap flag {_overlaps(original)} -> {_overlaps(sanitized)}"
    dropped = sorted(DROPPED & (set(original.keys()) - set(sanitized.keys())))
    if dropped:
        flags += f"; dropped as expected: {', '.join(dropped)}"
    if problems:
        return f"{source.name} {label} ({size}): OTS passed but changed meaning: {'; '.join(problems)} ({flags})", False
    return f"{source.name} {label} ({size}): OTS passed, same meaning ({flags})", True


def main():
    base = Path(sys.argv[1])
    sources = [base / name for name in sys.argv[2:]]
    with tempfile.TemporaryDirectory() as tmp, ProcessPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(check, source, flavor, tmp) for source in sources for flavor in FLAVORS]
        results = [job.result() for job in jobs]
    for line, _ in results:
        print(line)
    if not all(ok for _, ok in results):
        sys.exit(1)


if __name__ == "__main__":
    main()

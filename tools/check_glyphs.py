# 中心線の崩れの候補を洗い出す: 字ごとに、元の Noto Sans JP Thin の字形と中心線を同じ大きさで描いて重ね、
#   抜け = 元の字形の点のうち、中心線から R 点より離れたもの (線が抜けた所)
#   余り = 中心線の点のうち、元の字形から R 点より離れたもの (余計な線・大きくずれた線)
# を数える。抜けの多い順・余りの多い順に、build/check.tsv と見本 (check-missing.png・check-extra.png) を書く。
# 見本の色: 元の字形 = 青・中心線 = 白・抜け = 赤・余り = 黄。
# 使い方: ~/.venvs/plabo/bin/python -I tools/check_glyphs.py build fonts/NotoSansJP-Thin.otf
#         英字の組は: … check_glyphs.py build fonts/NotoSans-Thin.ttf latin
#         (check-latin.tsv と check-latin-<latin|greek|cyrillic|other>-<missing|extra>.png を書く)
import sys
import unicodedata
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

EM = 120  # 1 em の点の数
S = EM / 200  # データの目盛り (1 em = 200) → 点
CW, CH = 150, 150
BX, BY = 15, 122  # 原点 (左端のベースライン) の位置
R = 5  # 離れているとみなす距離 (点。0.042 em)
TOP = 120  # 見本に並べる数
THIN = None


def init(font_path):
    global THIN
    # 整形なし (BASIC) で描く。raqm (HarfBuzz) は単独の結合文字に点線の丸 (◌) を足し、それが抜けに数えられる (12-09)
    THIN = ImageFont.truetype(font_path, EM, layout_engine=ImageFont.Layout.BASIC)


def parse(line):
    code, data = line.split("\t")
    polylines = []
    for part in filter(None, data.split("|", 1)[1].split(";")):
        closed = part.startswith("@")
        polylines.append((closed, [tuple(int(v) for v in p.split(",")) for p in part.lstrip("@").split(" ")]))
    return int(code, 16), polylines


def layers(code, polylines):
    orig = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(orig).text((BX, BY), chr(code), font=THIN, fill=255, anchor="ls")
    orig = orig.point(lambda v: 255 if v > 100 else 0)
    line = Image.new("L", (CW, CH), 0)
    draw = ImageDraw.Draw(line)
    for closed, points in polylines:
        xy = [(BX + x * S, BY - y * S) for x, y in points]
        if closed:
            xy.append(xy[0])
        draw.line(xy, fill=255, width=1)
    o, l = np.array(orig) > 0, np.array(line) > 0
    near_l = np.array(line.filter(ImageFilter.MaxFilter(2 * R + 1))) > 0
    near_o = np.array(orig.filter(ImageFilter.MaxFilter(2 * R + 1))) > 0
    return o, l, o & ~near_l, l & ~near_o


def score(item):
    code, polylines = item
    o, l, missing, extra = layers(code, polylines)
    return code, int(missing.sum()), int(extra.sum()), int(o.sum())


def sheet(items, data, path, label_font):
    columns = 12
    rows = (len(items) + columns - 1) // columns
    image = Image.new("RGB", (columns * CW, rows * (CH + 20)), (14, 18, 32))
    draw = ImageDraw.Draw(image)
    for i, (code, missing, extra, _) in enumerate(items):
        o, l, m, e = layers(code, data[code])
        cell = np.zeros((CH, CW, 3), dtype=np.uint8)
        cell[:] = (14, 18, 32)
        cell[o] = (50, 80, 140)
        cell[l] = (255, 255, 255)
        cell[m] = (230, 60, 60)
        cell[e] = (240, 210, 60)
        x, y = (i % columns) * CW, (i // columns) * (CH + 20)
        image.paste(Image.fromarray(cell), (x, y + 20))
        draw.text((x + 4, y + 2), f"U+{code:04X} -{missing} +{extra}", font=label_font, fill=(160, 170, 190))
    image.save(path)


def group(code: int) -> str:
    """漢字 (統合漢字・拡張 A・互換漢字・拡張 B 以降)・かな (ひらがな・カタカナ・半角カナなど)・それ以外 (記号・欧文など)"""
    if 0x4E00 <= code <= 0x9FFF or 0x3400 <= code <= 0x4DBF or 0xF900 <= code <= 0xFAFF or code >= 0x20000:
        return "kanji"
    if 0x3040 <= code <= 0x30FF or 0x31F0 <= code <= 0x31FF or 0xFF65 <= code <= 0xFF9F:
        return "kana"
    return "other"


def script(code: int) -> str:
    """英字の組の分け方: ラテン・ギリシャ・キリル (Unicode の名前で)・それ以外"""
    name = unicodedata.name(chr(code), "")
    return next((s.lower() for s in ("LATIN", "GREEK", "CYRILLIC") if s in name), "other")


def main():
    base, font_path = Path(sys.argv[1]), sys.argv[2]
    set_name = sys.argv[3] if len(sys.argv) > 3 else "jp"
    prefix, grouping, groups = ("check", group, ("kanji", "kana", "other")) if set_name == "jp" else \
        (f"check-{set_name}", script, ("latin", "greek", "cyrillic", "other"))
    data = dict(parse(line) for line in (base / f"{set_name}.txt").read_text(encoding="utf-8").splitlines())
    init(font_path)
    with Pool(initializer=init, initargs=(font_path,)) as pool:
        scores = [s for s in pool.map(score, data.items(), chunksize=128) if s[3] > 0]
    with (base / f"{prefix}.tsv").open("w", encoding="utf-8") as f:
        f.write("code\tchar\tgroup\tmissing\textra\tink\n")
        for code, missing, extra, ink in sorted(scores, key=lambda s: -(s[1] + s[2])):
            f.write(f"U+{code:04X}\t{chr(code)}\t{grouping(code)}\t{missing}\t{extra}\t{ink}\n")
    label_font = ImageFont.load_default(13)
    for name in groups:
        members = [s for s in scores if grouping(s[0]) == name]
        if not members:
            continue
        sheet(sorted(members, key=lambda s: -s[1])[:TOP], data, base / f"{prefix}-{name}-missing.png", label_font)
        sheet(sorted(members, key=lambda s: -s[2])[:TOP], data, base / f"{prefix}-{name}-extra.png", label_font)
        counts = {limit: sum(1 for s in members if s[1] > limit) for limit in (20, 50, 100, 200)}
        print(f"{name}: {len(members)} glyphs; missing > 20/50/100/200: {counts[20]}/{counts[50]}/{counts[100]}/{counts[200]}; extra > 20: {sum(1 for s in members if s[2] > 20)}")


if __name__ == "__main__":
    main()

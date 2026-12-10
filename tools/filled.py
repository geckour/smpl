# 中心線では表せない塗りの字 (塗りの記号・白抜きの英字や数字・太い罫線など) を選び、Noto の字形のまま入れる字の一覧を書く。
# 元の Noto Sans JP Thin の字形を 1 em = 200 点で塗り、1 点ずつ削って (3×3 の最小値) 消えるまでの回数 (いちばん太い所の太さの半分の目安) を
# 数える。Thin の線は 1 em の 2.6% ほど (5 点。2〜3 回で消える) なので、DEPTH 回以上かかる字を塗りの字とする。結合文字は外す。
# 出力: build/depth.tsv (全部の字の回数。jp 以外の組は depth-<組>.tsv)・tools/noto-glyphs-jp.txt (選んだ字。手で足し引きしてよい)
# 使い方: ~/.venvs/plabo/bin/python -I tools/filled.py build fonts/NotoSansJP-Thin.otf [<組の名前> <一覧の出力先>]
#   組の名前 (既定 jp。コンマで並べられる) は、字を読む build/<組>.txt。地域ごとのファミリー (12-09 のあなたの「1: c」「Noto の分け方を
#   踏襲したいです」) は、tools/filled.py build fonts/NotoSansSC-Thin.otf sc tools/noto-glyphs-sc.txt のように地域ごとに書く (KR は kr,hangul)
import collections
import sys
import unicodedata
from multiprocessing import Pool
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

EM = 200
DEPTH = 10  # これ以上の回数で消える字を、塗りの字とする (半径 0.05 em ほど。8〜9 回は「，．：；÷∴」など点の大きい字で、中心線のままにする)
# 回数では塗りの字になるが、線にする字: ※ は点が大きいだけで、線にすると太さに合う (Noto Sans JP の ※ は wght 100〜900 で形が変わらない。
# 12-09 のあなたの「どちらもおすすめの形でお願いします」。細線化で消える点は FontGlyphs.kt が点にして描く)。¶ は塗りの玉をくり抜いて輪にし
# (tolerances.tsv の hollow)、ℊ ℮ は太い線の真ん中を線にする (12-10 のあなたの「¶ は C、ℊ ℮ は A」「2: a」= どのファミリーも)
KEEP_LINES = {"※", "¶", "ℊ", "℮"}
FONT = None


def init(font_path):
    global FONT
    FONT = ImageFont.truetype(font_path, EM)


def depth(code):
    image = Image.new("L", (320, 320))
    ImageDraw.Draw(image).text((60, 240), chr(code), font=FONT, fill=255, anchor="ls")
    image = image.point(lambda v: 255 if v > 127 else 0)
    steps = 0
    while image.getbbox() and steps < 60:
        image = image.filter(ImageFilter.MinFilter(3))
        steps += 1
    return code, steps


def main():
    base, font_path = Path(sys.argv[1]), sys.argv[2]
    groups = (sys.argv[3] if len(sys.argv) > 3 else "jp").split(",")
    group = "-".join(groups)
    out = Path(sys.argv[4]) if len(sys.argv) > 4 else Path(__file__).parent / "noto-glyphs-jp.txt"
    codes = [int(line.split("\t")[0], 16) for name in groups for line in (base / f"{name}.txt").read_text(encoding="utf-8").splitlines()]
    with Pool(initializer=init, initargs=(font_path,)) as pool:
        result = dict(pool.map(depth, codes, chunksize=64))
    with (base / ("depth.tsv" if group == "jp" else f"depth-{group}.tsv")).open("w", encoding="utf-8") as f:
        for code, steps in sorted(result.items()):
            f.write(f"U+{code:04X}\t{chr(code)}\t{steps}\n")
    histogram = collections.Counter(min(v, 20) for v in result.values())
    print("steps -> glyphs:", sorted(histogram.items()))
    for low, high in ((5, 5), (6, 6), (7, 7), (8, 9), (10, 60)):
        chosen = [chr(c) for c, v in sorted(result.items()) if low <= v <= high]
        print(f"{low}-{high}: {len(chosen)} {''.join(chosen[:200])}")
    chosen = [c for c, v in sorted(result.items()) if v >= DEPTH and unicodedata.category(chr(c)) not in ("Mn", "Me") and chr(c) not in KEEP_LINES]
    out.write_text(
        "# Noto の字形のまま入れる字 (中心線では表せない塗りの字)。filled.py が書く (削って消えるまでの回数が "
        f"{DEPTH} 以上。KEEP_LINES の字は除く)。1 行 1 字\n" + "".join(f"{chr(c)}\n" for c in chosen),
        encoding="utf-8",
    )
    print(f"wrote {out}: {len(chosen)} characters")


if __name__ == "__main__":
    main()

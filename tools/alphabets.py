# 字数の少ないアルファベット (12-10 から。5 つのファミリーすべてに共通の組として入れ、元のフォントの GSUB・GPOS を全部引き継ぐ):
# ヘブライ・アルメニア・ジョージア・チェロキー・エチオピア文字を Noto Sans <文字> Thin (fonts/NotoSans<文字>-Thin.ttf) から作る。
#   - 字 (charsets.py が alpha-<文字>-chars.txt に書く): 元のフォントの cmap の字のうち、ASCII・制御・書式の字 (Cc・Cf・Cs) と、英字の組と
#     ファミリーの組 (jp・kr・hangul・sc・tc・hk) にある字を除いたもの。2 つのフォントにある字 (アルメニアの句点 ։) は NAMES の前のものから。
#     書式の字 (ZWJ など) は英字の組と同じく入れない (ヘブライの ZWJ を挟む合字 3 つは、そのため届かず入らない)
#   - cmap にない字形 (charsets.py が alpha-<文字>-forms-glyphs.txt に書く): 字から GSUB の置き換えでたどって届く字形 (チェロキーの別の形・
#     エチオピアの数字のつながる形・アルメニアの合字)。このフォントでの名前は「文字のタグ.元の名前」(cher.uni13A0.alt など)
#   - 英字の組と重なる結合文字 (◌́ など。英字の組の字形で入る): 元のフォントの字形が位置のずれだけ違うものは、その文字の記号の位置合わせ
#     (GPOS) も引き継ぎ、記号のアンカーをずれの分だけ動かして、元のフォントと同じ所に付ける (shared_marks)。形が違うものは引き継がない
# 文字ごとのファミリー (12-10 から。選べるフォントが少ない文字を、文字ごとに別のファミリー (英字 + その文字) で足す。タイ・ラオは輪のない形と
# 輪のある形を別のファミリーにする): FAMILIES の文字を、
# Noto Sans <文字> Thin から、字数の少ないアルファベットと同じ作り (GSUB・GPOS を全部引き継ぐ) で作る。
#   - 字 (family_chars): 元のフォントの cmap の字のうち、ASCII・制御・書式の字 (ベンガル文字・デーヴァナーガリー・グジャラート文字・グルムキー文字・タミル文字・テルグ文字・カンナダ文字・マラヤーラム文字・オリヤー文字・シンハラ文字・ミャンマー文字・クメール文字・アラビア文字の ZWSP・ZWNJ・ZWJ は入れる。FORMAT_CHARS) と、
#     英字の組 (latin) と英字の記号の組 (latinshared) にある字を除いたもの。◌ と NBSP は、その文字の記号を見せる土台なので、英字の記号の組に入れず、その文字のフォントのものを使う (OWN_BASES。12-10 から。
#     輪のない形の ◌ は Noto Sans と同じ字形・輪のある形の ◌ は大きさの違う別の形)。12-12 から、NBSP の送り幅は英字の組の空白にそろえ
#     (build_font.match_nbsp)、◌ には英字の元のフォントの記号のアンカーも、大きさと位置を合わせて足す (build_font.main の ring_layout)
from pathlib import Path

import unicodedata
from fontTools import subset
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

NAMES = ("Hebrew", "Armenian", "Georgian", "Cherokee", "Ethiopic")  # この順に、前のフォントの字が勝つ
FAMILIES = ("Thai", "ThaiLooped", "Lao", "LaoLooped", "Bengali", "Devanagari", "Gujarati", "Gurmukhi", "Tamil", "Telugu", "Kannada", "Malayalam", "Oriya", "Sinhala", "Myanmar", "Khmer", "Arabic")  # 文字ごとのファミリー (英字 + その文字。tools/all.sh の SCRIPT_FAMILIES と同じ)
OWN_BASES = (0x00A0, 0x25CC)  # 文字ごとのファミリーで、その文字のフォントのものを使う字 (NBSP・◌)
# 文字ごとのファミリーで、書式の字 (Cf) のうち入れるもの (元のフォントの cmap にあれば)。ベンガル文字 (12-10 から): 元の GSUB がヴェーダの
# 記号 ᳵ ᳶ とレフの元の位置を ZWSP の字形に置き換え、ZWJ・ZWNJ で形が変わる (ত্‍ → ৎ など)。入れないと組み方が 36 行で元と違った
FORMAT_CHARS = {"Bengali": (0x200B, 0x200C, 0x200D), "Devanagari": (0x200B, 0x200C, 0x200D), "Gujarati": (0x200B, 0x200C, 0x200D), "Gurmukhi": (0x200B, 0x200C, 0x200D), "Tamil": (0x200B, 0x200C, 0x200D), "Telugu": (0x200B, 0x200C, 0x200D), "Kannada": (0x200B, 0x200C, 0x200D), "Malayalam": (0x200B, 0x200C, 0x200D), "Oriya": (0x200B, 0x200C, 0x200D), "Sinhala": (0x200B, 0x200C, 0x200D), "Myanmar": (0x200B, 0x200C, 0x200D), "Khmer": (0x200B, 0x200C, 0x200D), "Arabic": (0x200B, 0x200C, 0x200D, 0x0600, 0x0601, 0x0602, 0x0603, 0x0604, 0x0605, 0x06DD, 0x0890, 0x0891, 0x08E2)}  # デーヴァナーガリーも 12-10 から (ZWJ がないと睫毛形の र (र्‍य) にならない。3 つはベンガルとそろえた)。グジャラート・グルムキー・タミル・テルグ・カンナダ・マラヤーラム・オリヤー・シンハラ・ミャンマー・クメール・アラビアもそろえた。アラビアは数字の記号 (؀ ۝ など。続く数字の下や周りに広がる形のある書式の字) も入れる (12-11 から)
SKIPPED = ("Cc", "Cf", "Cs")
SAME_SIZE = 1  # 重なる結合文字の外枠の大きさの差がこれ以下なら、位置のずれだけとみなす (単位。1 em = 1000)


def font_path(fonts, name) -> Path:
    return Path(fonts) / f"NotoSans{name}-Thin.ttf"


def script_tag(font: TTFont) -> str:
    """元のフォントの文字のタグ (hebr など。GSUB・GPOS の DFLT と latn 以外の script。オリヤー文字のフォントは latn にも aalt だけを
    持つ (12-11 から latn も飛ばす))"""
    for tag in ("GSUB", "GPOS"):
        if tag in font:
            for record in font[tag].table.ScriptList.ScriptRecord:
                if record.ScriptTag not in ("DFLT", "latn"):
                    return record.ScriptTag
    raise SystemExit(f"no script in {font.reader.file.name}")


def glyph_prefix(font: TTFont) -> str:
    """cmap にない字形の名前の頭 (「thai.uni0E39.small」の thai)。文字のタグから後ろの空白を除いたもの (12-12 から。ラオ文字のタグは「lao 」で、
    前は「lao .uni0EB9.narrow」のように字の名前に空白が入っていた。Fontspector の valid_glyphnames が FAIL)"""
    return script_tag(font).rstrip()


def chars(fonts, taken) -> dict:
    """{文字の名前: [コードポイント]}。taken: 英字の組とファミリーの組の字 (除く)"""
    taken, result = set(taken), {}
    for name in NAMES:
        cmap = TTFont(font_path(fonts, name), lazy=True).getBestCmap()
        result[name] = [c for c in sorted(cmap) if not 0x20 <= c <= 0x7E and unicodedata.category(chr(c)) not in SKIPPED and c not in taken]
        taken |= set(result[name])
    return result


def family_chars(fonts, name, taken) -> list:
    """文字ごとのファミリーの字 (コードポイント)。taken: 英字の組と英字の記号の組の字 (除く)。書式の字は FORMAT_CHARS にあるものだけ。
    元のフォントで同じ字形を指す字は、いちばん小さいコードポイントの字だけ (12-11 から。アラビア文字のフォントは、ふつうの字 (آ U+0622 など) と
    表示用の独立形 (U+FE81 など) が同じ字形を指す。両方を字に入れると、GSUB・GPOS を引き継ぐときの名前の付け替えがあとの字で上書きされ、
    規則がふつうの字に当たらなかった。外した字は build_font.py が cmap で同じ字形を指す (aliases))"""
    cmap = TTFont(font_path(fonts, name), lazy=True).getBestCmap()
    keep = set(FORMAT_CHARS.get(name, ()))
    chosen = [c for c in sorted(cmap) if not 0x20 <= c <= 0x7E and (unicodedata.category(chr(c)) not in SKIPPED or c in keep) and c not in set(taken)]
    seen = set()
    result = []
    for c in chosen:
        if cmap[c] not in seen:
            seen.add(cmap[c])
            result.append(c)
    return result


def aliases(cmap, codes, present) -> dict:
    """{コードポイント: 同じ字形を指す字}: 元のフォントの cmap で、codes (このフォントに入れた字) のどれかと同じ字形を指す字のうち、present
    (このフォントにある字) にないもの (12-11 から。family_chars が外した表示用の独立形など)。同じ字形の字は、いちばん小さいコードポイントの字に"""
    by_glyph = {}
    for c in sorted(codes, reverse=True):
        by_glyph[cmap[c]] = c
    return {c: by_glyph[g] for c, g in sorted(cmap.items()) if c not in present and g in by_glyph}


def _bounds(font: TTFont, glyph: str):
    pen = BoundsPen(font.getGlyphSet())
    font.getGlyphSet()[glyph].draw(pen)
    return pen.bounds


def shared_marks(font: TTFont, reference: TTFont, codes) -> dict:
    """{コードポイント: (x, y のずれ)}: codes (英字の組にある字) のうち、元のフォントにある結合文字で、英字の元のフォント (reference) の字形と
    位置のずれだけが違うもの。ずれ = 英字の字形 - 元の字形 (外枠の左下)"""
    cmap, ref_cmap = font.getBestCmap(), reference.getBestCmap()
    result = {}
    for code in sorted(codes):
        if code not in cmap or code not in ref_cmap or not unicodedata.category(chr(code)).startswith("M"):
            continue
        mine, ref = _bounds(font, cmap[code]), _bounds(reference, ref_cmap[code])
        if mine is None or ref is None:
            if mine is None and ref is None:
                result[code] = (0, 0)
            continue
        if all(abs((ref[i + 2] - ref[i]) - (mine[i + 2] - mine[i])) <= SAME_SIZE for i in (0, 1)):
            result[code] = (ref[0] - mine[0], ref[1] - mine[1])
    return result


def layout_subset(path, codes, glyphs=(), closure=False) -> TTFont:
    """元のフォントを codes の字と glyphs の字形と、全部の feature (と GDEF) に絞ったもの。部品の字を引き込まないように、絞る前に輪郭を
    外す。closure: 置き換えで届く字形も足す (forms で、届く字形を探すとき)"""
    font = TTFont(path)
    for tag in ("glyf", "loca"):
        if tag in font:
            del font[tag]
    options = subset.Options()
    options.layout_features = ["*"]
    options.layout_closure = closure
    options.name_IDs = []
    options.notdef_outline = False
    options.glyph_names = True
    options.bidi_closure = False
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes=codes, glyphs=list(glyphs))
    subsetter.subset(font)
    return font


def _sources(font: TTFont) -> dict:
    """{置き換えの結果の字形: 元の字形} (GSUB の 1 対 1・1 対多・別の形・合字 (最初の部分) から)"""
    result = {}
    for lookup in font["GSUB"].table.LookupList.Lookup if "GSUB" in font else []:
        for sub in lookup.SubTable:
            sub = getattr(sub, "ExtSubTable", sub)
            if hasattr(sub, "mapping"):  # 1 対 1 (字形の名前) と 1 対多 (名前の並び。タイの ำ → ํ า など)
                pairs = [(o, i) for i, outs in sub.mapping.items() for o in ([outs] if isinstance(outs, str) else outs)]
            elif hasattr(sub, "alternates"):
                pairs = [(o, i) for i, outs in sub.alternates.items() for o in outs]
            elif hasattr(sub, "ligatures"):
                pairs = [(lig.LigGlyph, first) for first, ligs in sub.ligatures.items() for lig in ligs]
            else:
                continue
            for out, source in pairs:
                result.setdefault(out, source)
    return result


def forms(path, codes) -> dict:
    """{元の名前: (元のフォントの字形の番号, 代わりのコードポイント)}: codes の字から置き換えで届く、cmap にない字形。代わりのコードポイントは、
    置き換えをさかのぼって着く字 (FontGlyphs.kt が字ごとの許容を引くのに使う)"""
    original = TTFont(path)
    order, code_of = original.getGlyphOrder(), {g: c for c, g in sorted(original.getBestCmap().items(), reverse=True)}
    closed = layout_subset(path, codes, closure=True)
    back = _sources(original)
    result = {}
    for glyph in closed.getGlyphOrder():
        if glyph == ".notdef" or glyph in code_of:
            continue
        seen, current = set(), glyph
        while current not in code_of and current in back and current not in seen:
            seen.add(current)
            current = back[current]
        result[glyph] = (order.index(glyph), code_of.get(current, 0x25CC))
    return result

# smpl

[日本語](README.ja.md)

smpl is a family of monoline fonts drawn with straight strokes, like a low-poly polyline. The glyphs of Noto Sans Thin and of the Thin weights of other Noto Sans fonts are filled, thinned down to their centre lines, simplified into polylines, and stroked at a fixed width.

## Families

Like Noto, the CJK fonts are split by region into five families: **smpl JP** (Japanese), **smpl KR** (Korean), **smpl SC** (Simplified Chinese), **smpl TC** (Traditional Chinese, Taiwan) and **smpl HK** (Traditional Chinese, Hong Kong). Each has Latin, Greek and Cyrillic from Noto Sans, the characters of its region from the Noto Sans font of that region (the same Han character can differ by region), and Hebrew, Armenian, Georgian, Cherokee and Ethiopic. They support vertical writing.

Other scripts have a family each, with Latin, Greek and Cyrillic: **smpl Thai**, **smpl Thai Looped**, **smpl Lao**, **smpl Lao Looped**, **smpl Bengali**, **smpl Devanagari**, **smpl Gujarati**, **smpl Gurmukhi**, **smpl Tamil**, **smpl Telugu**, **smpl Kannada**, **smpl Malayalam**, **smpl Oriya**, **smpl Sinhala**, **smpl Myanmar**, **smpl Khmer** and **smpl Arabic**.

The GSUB and GPOS tables of the source fonts are kept in full, so conjuncts, mark positioning, joining forms and kerning work as in Noto.

Every family comes in Light, Regular and Bold, and as a variable font (wght 300–700).

## Download

The fonts are on the [Releases](../../releases) page, one zip per family:

- `smpl<Family>[wght].ttf`: the variable font
- `static/`: Light, Regular and Bold
- `webfonts/`: WOFF2 files for the web
- `OFL.txt`: the license

Install either the variable font or the static fonts, not both, as they share the family name.

## How the shapes are made

- Centre lines are simplified with a tolerance of 6% of the em. A few characters use a finer tolerance so that they keep their shape (`tools/tolerances.tsv`), such as the Thai and Lao letters told apart by a small notch on top or a zigzag at the bottom (ด and ต, ช and ซ, ດ and ຕ).
- Small flat rings in Hangul (such as the ㅇ between ㅗ and ㅜ) are simplified again more finely where simplifying would squash them into triangles.
- Filled symbols that a centre line cannot show (● ■ ★ and so on) are taken from the Noto variable fonts at the weight that matches the stroke.
- Filled parts of letters are hollowed into small rings before tracing: ¶ ⁋ ᴥ ᵜ, and the balls and dots of Gujarati, Gurmukhi, Oriya, Myanmar, Khmer, Devanagari and Bengali. Traced as they are, the balls would vanish, and Gujarati મ would look like પ. The thinnest balls of Gurmukhi do not become rings and still vanish.
- In Bengali, Devanagari and Gurmukhi, the ends of the headline that reach the edge of a letter in the source are extended past the advance at every weight, as far as in the source, so that the headlines join. The headlines are levelled to one height per family. The joining strokes of Arabic are extended in the same way.
- The CJK families take their vertical forms, vert and vrt2, vertical metrics and BASE from their Noto sources.

## Building

```bash
bash tools/glyphs.sh                # writes the centre lines to build/ (about 15 minutes; bash tools/glyphs.sh Kannada writes only that family)
bash tools/all.sh                   # builds the three weights and the variable font of each family, checks every glyph, runs OTS and draws specimens (about 90 minutes for all 22; bash tools/all.sh Thai Lao builds only those)
python3 -I tools/package.py build   # writes one zip per family to build/dist/
```

- Requirements: `kotlinc` and `kotlin`, Python 3 with fontTools, skia-pathops, pyclipper, Pillow (with libraqm), numpy and opentype-sanitizer, and HarfBuzz's `hb-shape`. `glyphs.sh` sets `JAVA_HOME` to the JBR of Android Studio on macOS; change it for other setups.
- The scripts use `python3`. Set `PYTHON` to use another interpreter, such as one in a virtual environment: `PYTHON=<venv>/bin/python bash tools/all.sh`.
- The comments in the tools, which explain each step, are in Japanese.

## Source fonts

| File | Font and version | Source | Used for |
| - | - | - | - |
| `NotoSans-Thin.ttf` | Noto Sans Thin 2.015 | `notofonts/notofonts.github.io`, `fonts/NotoSans/unhinted/ttf/` | Latin, Greek and Cyrillic, and their kerning |
| `NotoSansJP-Thin.otf` | Noto Sans JP Thin 2.004 | `notofonts/noto-cjk`, `Sans/SubsetOTF/JP/` | smpl JP, with vertical writing |
| `NotoSansKR-Thin.otf` | Noto Sans KR Thin 2.004 | `notofonts/noto-cjk`, `Sans/SubsetOTF/KR/` | smpl KR, with vertical writing |
| `NotoSansSC-Thin.otf` | Noto Sans SC Thin 2.004 | `notofonts/noto-cjk`, `Sans/SubsetOTF/SC/` | smpl SC, with vertical writing |
| `NotoSansTC-Thin.otf` | Noto Sans TC Thin 2.004 | `notofonts/noto-cjk`, `Sans/SubsetOTF/TC/` | smpl TC, with vertical writing |
| `NotoSansHK-Thin.otf` | Noto Sans HK Thin 2.004 | `notofonts/noto-cjk`, `Sans/SubsetOTF/HK/` | smpl HK, with vertical writing |
| `NotoSansHebrew-Thin.ttf` | Noto Sans Hebrew Thin 3.001 | `notofonts/notofonts.github.io`, `fonts/NotoSansHebrew/unhinted/ttf/` | Hebrew in the CJK families |
| `NotoSansArmenian-Thin.ttf` | Noto Sans Armenian Thin 2.008 | the same, `fonts/NotoSansArmenian/unhinted/ttf/` | Armenian in the CJK families |
| `NotoSansGeorgian-Thin.ttf` | Noto Sans Georgian Thin 2.005 | the same, `fonts/NotoSansGeorgian/unhinted/ttf/` | Georgian in the CJK families |
| `NotoSansCherokee-Thin.ttf` | Noto Sans Cherokee Thin 2.001 | the same, `fonts/NotoSansCherokee/unhinted/ttf/` | Cherokee in the CJK families |
| `NotoSansEthiopic-Thin.ttf` | Noto Sans Ethiopic Thin 2.102 | the same, `fonts/NotoSansEthiopic/unhinted/ttf/` | Ethiopic in the CJK families |
| `NotoSansThai-Thin.ttf` | Noto Sans Thai Thin 2.002 | the same, `fonts/NotoSansThai/unhinted/ttf/` | smpl Thai |
| `NotoSansThaiLooped-Thin.ttf` | Noto Sans Thai Looped Thin 2.000 | the same, `fonts/NotoSansThaiLooped/unhinted/ttf/` | smpl Thai Looped |
| `NotoSansLao-Thin.ttf` | Noto Sans Lao Thin 2.003 | the same, `fonts/NotoSansLao/unhinted/ttf/` | smpl Lao |
| `NotoSansLaoLooped-Thin.ttf` | Noto Sans Lao Looped Thin 1.002 | the same, `fonts/NotoSansLaoLooped/unhinted/ttf/` | smpl Lao Looped |
| `NotoSansBengali-Thin.ttf` | Noto Sans Bengali Thin 3.011 | the same, `fonts/NotoSansBengali/unhinted/ttf/` | smpl Bengali |
| `NotoSansDevanagari-Thin.ttf` | Noto Sans Devanagari Thin 2.007 | the same, `fonts/NotoSansDevanagari/unhinted/ttf/` | smpl Devanagari |
| `NotoSansGujarati-Thin.ttf` | Noto Sans Gujarati Thin 2.106 | the same, `fonts/NotoSansGujarati/unhinted/ttf/` | smpl Gujarati |
| `NotoSansGurmukhi-Thin.ttf` | Noto Sans Gurmukhi Thin 2.004 | the same, `fonts/NotoSansGurmukhi/unhinted/ttf/` | smpl Gurmukhi |
| `NotoSansTamil-Thin.ttf` | Noto Sans Tamil Thin 2.004 | the same, `fonts/NotoSansTamil/unhinted/ttf/` | smpl Tamil |
| `NotoSansTelugu-Thin.ttf` | Noto Sans Telugu Thin 2.005 | the same, `fonts/NotoSansTelugu/unhinted/ttf/` | smpl Telugu |
| `NotoSansKannada-Thin.ttf` | Noto Sans Kannada Thin 2.006 | the same, `fonts/NotoSansKannada/unhinted/ttf/` | smpl Kannada |
| `NotoSansMalayalam-Thin.ttf` | Noto Sans Malayalam Thin 2.104 | the same, `fonts/NotoSansMalayalam/unhinted/ttf/` | smpl Malayalam |
| `NotoSansOriya-Thin.ttf` | Noto Sans Oriya Thin 2.007 | the same, `fonts/NotoSansOriya/unhinted/ttf/` | smpl Oriya |
| `NotoSansSinhala-Thin.ttf` | Noto Sans Sinhala Thin 3.000 | the same, `fonts/NotoSansSinhala/unhinted/ttf/` | smpl Sinhala |
| `NotoSansMyanmar-Thin.ttf` | Noto Sans Myanmar Thin 2.107 | the same, `fonts/NotoSansMyanmar/unhinted/ttf/` | smpl Myanmar |
| `NotoSansKhmer-Thin.ttf` | Noto Sans Khmer Thin 2.004 | the same, `fonts/NotoSansKhmer/unhinted/ttf/` | smpl Khmer |
| `NotoSansArabic-Thin.ttf` | Noto Sans Arabic Thin 2.013 | the same, `fonts/NotoSansArabic/unhinted/ttf/` | smpl Arabic |
| `NotoSansJP-VF.ttf` | Noto Sans JP 2.004 (variable, wght 100–900) | `google/fonts`, `ofl/notosansjp/NotoSansJP[wght].ttf` | filled symbols in smpl JP |
| `NotoSansKR-VF.ttf`, `NotoSansSC-VF.ttf`, `NotoSansTC-VF.ttf`, `NotoSansHK-VF.ttf` | Noto Sans KR, SC, TC and HK 2.004 (variable, wght 100–900) | `google/fonts`, `ofl/notosans{kr,sc,tc,hk}/NotoSans{KR,SC,TC,HK}[wght].ttf` | filled symbols in smpl KR, SC, TC and HK |
| `NotoSans-VF.ttf` | Noto Sans 2.015 (variable, wght and wdth) | `google/fonts`, `ofl/notosans/NotoSans[wdth,wght].ttf` | filled symbols in the Latin set |

## License

- The fonts are licensed under the SIL Open Font License 1.1. They are derived from Noto fonts under the same license. The copyright notices of the source fonts are kept, followed by "Copyright 2026 geckour."; the CJK families keep Adobe's Reserved Font Name 'Source'. No Reserved Font Name is added. Each zip has an `OFL.txt` with the copyright lines of its family.
- The source fonts in `fonts/` are under the SIL Open Font License 1.1, with their license files next to them (`*-OFL.txt` and `NotoSansCJK-LICENSE.txt`).
- The build tools (`tools/`) are licensed under the GNU Affero General Public License v3.0 (`LICENSE`). This license does not apply to the fonts.

# smpl

[日本語](README.ja.md)

Monoline fonts drawn with straight strokes, like a low-poly polyline.

The glyphs of the Thin weights of Noto Sans are filled, thinned down to their centre lines, simplified into polylines, and stroked at a fixed width.

## Families

### Regional families

Like Noto, the CJK fonts are split by region into five families.

| Family | Language |
| - | - |
| smpl JP | Japanese |
| smpl KR | Korean |
| smpl SC | Simplified Chinese |
| smpl TC | Traditional Chinese (Taiwan) |
| smpl HK | Traditional Chinese (Hong Kong) |

- Latin, Greek and Cyrillic come from Noto Sans, and the other characters from the Noto Sans font of the region (the same Han character can differ by region).
- They also have Hebrew, Armenian, Georgian, Cherokee and Ethiopic, the same in all five, from Noto Sans Hebrew, Armenian, Georgian, Cherokee and Ethiopic.
- They support vertical writing.

### Script families

Other scripts have a family each, like Noto. Each has Latin, Greek and Cyrillic and its script, without CJK or vertical writing.

| Family | Script |
| - | - |
| smpl Thai | Thai (loopless) |
| smpl Thai Looped | Thai (looped) |
| smpl Lao | Lao (loopless) |
| smpl Lao Looped | Lao (looped) |
| smpl Bengali | Bengali (with Assamese) |
| smpl Devanagari | Devanagari (with Vedic signs) |
| smpl Gujarati | Gujarati |
| smpl Gurmukhi | Gurmukhi (Punjabi) |
| smpl Tamil | Tamil |
| smpl Telugu | Telugu |
| smpl Kannada | Kannada |
| smpl Malayalam | Malayalam |
| smpl Oriya | Oriya (Odia) |
| smpl Sinhala | Sinhala |
| smpl Myanmar | Myanmar (with Shan, Mon and others) |
| smpl Khmer | Khmer |
| smpl Arabic | Arabic (with Persian, Urdu and others) |

Each is made from the Noto Sans font of the same name, such as Noto Sans Thai.

### In every family

- Thin, Light, Regular and Bold, and a variable font (wght 100–700). The strokes are 10, 30, 60 and 100 units wide (1 em = 1000).
- The GSUB and GPOS tables of the source fonts are kept in full, so mark positioning, kerning, conjuncts and alternate forms work as in Noto.
- File names such as `smplJP-Regular.ttf`, `smplJP[wght].ttf` and `smplThaiLooped-Regular.ttf`.

## Download

The fonts are on the [Releases](../../releases) page, one zip per family:

- `smpl<Family>[wght].ttf`: the variable font
- `static/`: Thin, Light, Regular and Bold
- `webfonts/`: WOFF2 files for the web
- `OFL.txt`: the license

Install either the variable font or the static fonts, not both, as they share the family name.

On Windows, apps that draw text with GDI offer only Regular from the variable font of smpl SC, as GDI does not list the weights of a variable font with as many glyphs as it has (34,689). DirectWrite, GDI+, WPF and browsers show all four weights. To use Thin, Light or Bold of smpl SC in GDI apps, install the static fonts.

## How the shapes are made

### Simplifying

- Centre lines are simplified into polylines with a tolerance of 6% of the em.
- The 12 Thai and Lao letters told apart by a small notch on top or a zigzag at the bottom (ด and ต, ช and ซ, ດ and ຕ and others) are simplified more finely, so that the notches stay (`tools/tolerances.tsv`).
- Small flat rings in Hangul (such as the ㅇ between ㅗ and ㅜ) are simplified again more finely where simplifying shrinks them a lot, so that they do not turn into triangles.

### Filled parts

- Filled symbols that a centre line cannot show (● ■ ★ and so on) are taken from the Noto variable fonts, at the weight that matches the stroke. They cannot be thinner than the thinnest Noto weight, so in Thin they stay as in Light (━ ┣ 【 】 and the like look heavier than the strokes).
- Filled parts of letters are hollowed into rings before tracing. Traced as they are, the balls would vanish, and Gujarati મ would look like પ, and Devanagari म like प.
  - ¶ ⁋ ᴥ ᵜ
  - the balls on stroke ends and roots in Gujarati, Devanagari and Bengali
  - the teardrops in Gurmukhi (the thinnest do not become rings and still vanish)
  - the balls on stroke ends in Oriya
  - the dots of the dotted forms in Myanmar (consonant + U+FE00)
  - the small dots in Khmer, such as on ង
- The characters to hollow are listed in `tools/tolerances.tsv`, except for three scripts whose lists include characters that other families also have:
  - Myanmar (with ◌): `tools/tolerances-myanmar.tsv`
  - Bengali (with ◌): `tools/tolerances-bengali.tsv`
  - Devanagari (with ꠳ ꠴ ꠵): `tools/tolerances-devanagari.tsv`

### Joining strokes

- In Bengali, Devanagari and Gurmukhi, the headlines join the next letter:
  - the ends of the headline that reach the edge of a letter in the source are extended past the advance, as far as in the source, at every weight
  - the headlines are levelled to one height per family
- The joining strokes of Arabic are extended in the same way. Only the nearly level strokes that run from the ends are levelled.

### Others

- The regional families take their vertical forms (such as the small kana moved to the top right, and the rotated ー 〜), vert and vrt2, vertical metrics (vhea and vmtx) and BASE from their Noto sources.
- The line height of the script families comes from Noto Sans and the font of the script. Their usWinAscent and usWinDescent are raised so that the glyphs of every weight fit, as the strokes of Bold reach beyond the Noto Thin outlines.
- The dots of the dotted circle (◌) are outlines of squares turned 45 degrees, drawn with a line 10 units wide at every weight. They sit at the centres of the dots in the Noto source, and each square is as large in area as those dots. Where the dots of the Noto source grow with the weight (CJK, Arabic and Khmer), they are taken at the weight that matches the stroke, as for the filled symbols.
- The dotted circle takes the marks of each source font that has one (Noto Sans, Noto Sans Hebrew, Armenian and Ethiopic, and the font of the script), with the anchors scaled and moved to the size and position of the dotted circle in smpl.
- The no-break space is as wide as the space.
- The script families also have the 97 symbols (“ ” – … × and others) that the regional families take from the CJK fonts, from Noto Sans.
- Characters that map to the same glyph in the source font (such as Arabic letters and their isolated presentation forms) map to the same glyph.

## Building

```bash
bash tools/glyphs.sh                # writes the centre lines to build/
bash tools/all.sh                   # builds the fonts, checks them and draws specimens
python3 -I tools/package.py build   # writes the zips to build/dist/
```

- `glyphs.sh`: about 15 minutes. Name a family, such as `bash tools/glyphs.sh Kannada`, to write only that family.
- `all.sh`: builds the four weights and the variable font of each family, checks every glyph, runs OTS, and draws specimens.
  - About two and a quarter hours for all 22 families. Name families, such as `bash tools/all.sh Thai Lao`, to build only those.
  - `tools/check_layout.py` shapes the same text with the source font and the built font in HarfBuzz (`hb-shape`), and compares them.
- `package.py`: writes the zips described in Download.
- Each tool is described at the top of its file, in Japanese.

### Requirements

- `kotlinc` and `kotlin`. `glyphs.sh` sets `JAVA_HOME` to the JBR of Android Studio on macOS; change it for other setups.
- Python 3 with fontTools, skia-pathops, pyclipper, Pillow (with libraqm), numpy and opentype-sanitizer
- HarfBuzz's `hb-shape`

The scripts use `python3`. To use another interpreter, such as one in a virtual environment, set `PYTHON`: `PYTHON=<venv>/bin/python bash tools/all.sh`.

### Lists of filled symbols

The lists of filled symbols (`tools/noto-glyphs-<region>.txt`) are written by `tools/filled.py`. `all.sh` does not run it; run it when the characters of a family change.

```bash
python3 -I tools/filled.py build fonts/NotoSansJP-Thin.otf
python3 -I tools/filled.py build fonts/NotoSansKR-Thin.otf kr,hangul tools/noto-glyphs-kr.txt
python3 -I tools/filled.py build fonts/NotoSansSC-Thin.otf sc tools/noto-glyphs-sc.txt                  # TC and HK alike
python3 -I tools/filled.py build fonts/NotoSans-Thin.ttf latinshared tools/noto-glyphs-latinshared.txt   # the symbols of the script families
```

## Files

- `tools/`: the build tools
  - `Skeleton.kt`: thinning, tracing and simplifying. The tracing does not break lines where thinning leaves them two pixels thick.
  - `FontGlyphs.kt`: writes the centre lines
- `fonts/`: the source fonts (below)
- `build/`: the output (not in Git). The zips go to `build/dist/`.
- `LICENSE`: the license of the build tools (GNU AGPL v3)

## Source fonts

| File | Font and version | Source | Used for |
| - | - | - | - |
| `NotoSans-Thin.ttf` | Noto Sans Thin 2.015 | `notofonts/notofonts.github.io`, `fonts/NotoSans/unhinted/ttf/` | Latin, Greek and Cyrillic, and their kerning |
| `NotoSansJP-Thin.otf` | Noto Sans JP Thin 2.004 | `notofonts/noto-cjk`, `Sans/SubsetOTF/JP/` | smpl JP, with vertical writing |
| `NotoSansKR-Thin.otf` | Noto Sans KR Thin 2.004 | `notofonts/noto-cjk`, `Sans/SubsetOTF/KR/` | smpl KR, with vertical writing |
| `NotoSansSC-Thin.otf` | Noto Sans SC Thin 2.004 | `notofonts/noto-cjk`, `Sans/SubsetOTF/SC/` | smpl SC, with vertical writing |
| `NotoSansTC-Thin.otf` | Noto Sans TC Thin 2.004 | `notofonts/noto-cjk`, `Sans/SubsetOTF/TC/` | smpl TC, with vertical writing |
| `NotoSansHK-Thin.otf` | Noto Sans HK Thin 2.004 | `notofonts/noto-cjk`, `Sans/SubsetOTF/HK/` | smpl HK, with vertical writing |
| `NotoSansHebrew-Thin.ttf` | Noto Sans Hebrew Thin 3.001 | `notofonts/notofonts.github.io`, `fonts/NotoSansHebrew/unhinted/ttf/` | Hebrew in the regional families |
| `NotoSansArmenian-Thin.ttf` | Noto Sans Armenian Thin 2.008 | the same, `fonts/NotoSansArmenian/unhinted/ttf/` | Armenian in the regional families |
| `NotoSansGeorgian-Thin.ttf` | Noto Sans Georgian Thin 2.005 | the same, `fonts/NotoSansGeorgian/unhinted/ttf/` | Georgian in the regional families |
| `NotoSansCherokee-Thin.ttf` | Noto Sans Cherokee Thin 2.001 | the same, `fonts/NotoSansCherokee/unhinted/ttf/` | Cherokee in the regional families |
| `NotoSansEthiopic-Thin.ttf` | Noto Sans Ethiopic Thin 2.102 | the same, `fonts/NotoSansEthiopic/unhinted/ttf/` | Ethiopic in the regional families |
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
| `NotoSansJP-VF.ttf` | Noto Sans JP 2.004 (variable, wght 100–900) | `google/fonts`, `ofl/notosansjp/NotoSansJP[wght].ttf` | filled symbols and the dotted circle in smpl JP |
| `NotoSansKR-VF.ttf`, `NotoSansSC-VF.ttf`, `NotoSansTC-VF.ttf`, `NotoSansHK-VF.ttf` | Noto Sans KR, SC, TC and HK 2.004 (variable, wght 100–900) | `google/fonts`, `ofl/notosans{kr,sc,tc,hk}/NotoSans{KR,SC,TC,HK}[wght].ttf` | filled symbols and the dotted circle in smpl KR, SC, TC and HK |
| `NotoSans-VF.ttf` | Noto Sans 2.015 (variable, wght and wdth) | `google/fonts`, `ofl/notosans/NotoSans[wdth,wght].ttf` | filled symbols in the Latin set |
| `NotoSansArabic-VF.ttf`, `NotoSansKhmer-VF.ttf` | Noto Sans Arabic 2.013 and Noto Sans Khmer 2.003 (variable, wght and wdth) | `notofonts/notofonts.github.io`, `fonts/NotoSans{Arabic,Khmer}/unhinted/variable-ttf/NotoSans{Arabic,Khmer}[wdth,wght].ttf` | the dotted circle in smpl Arabic and Khmer |

## License

### Fonts

The fonts are derived from Noto fonts, and are licensed under the same SIL Open Font License 1.1.

- The copyright notices of the source fonts are kept, followed by "Copyright 2026 geckour."
  - regional families: Noto Sans, the five fonts of Hebrew to Ethiopic, and Adobe (with its Reserved Font Name 'Source')
  - script families: Noto Sans and the font of the script
- No Reserved Font Name is added.
- Each zip has an `OFL.txt` with the copyright lines of its family and the text of the OFL 1.1 (`tools/package.py`).

### Source fonts

The source fonts in `fonts/` are under the SIL Open Font License 1.1, with their license files next to them (`*-OFL.txt` and `NotoSansCJK-LICENSE.txt`).

### Build tools

The build tools (`tools/`) are licensed under the GNU Affero General Public License v3.0 (`LICENSE`). This license does not apply to the fonts.

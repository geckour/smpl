# 配るファイルを作る (12-11 から): ファミリーごとに 1 つの ZIP。中身はフォルダー smpl<ファミリー>/ の下に、Google Fonts のダウンロードと同じく
#   smpl<ファミリー>[wght].ttf          可変フォント
#   static/smpl<ファミリー>-Light.ttf    固定の 4 つ (Thin・Light・Regular・Bold)
#   webfonts/smpl<ファミリー>*.woff2     ウェブ用 (可変と固定の 4 つを WOFF2 にしたもの)
#   OFL.txt                              そのファミリーの著作権の行 (名前の欄の 0 番を 1 行ずつ) と、SIL Open Font License 1.1 の本文
# 使い方: python3 -I tools/package.py build [ファミリー …]  → build/dist/smpl<ファミリー>-<バージョン>.zip (既定は 22 のファミリー全部)。
#   フォントは all.sh が組んだもの (build/smpl<ファミリー>-*.ttf・[wght].ttf) を使う
import io
import re
import sys
import zipfile
from datetime import datetime
from pathlib import Path

from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).parent))  # python -I では、このディレクトリが読み込みの道にない
import alphabets  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REGIONS = ("JP", "KR", "SC", "TC", "HK")
FAMILIES = REGIONS + alphabets.FAMILIES  # all.sh と同じ並び
STYLES = ("Thin", "Light", "Regular", "Bold")
# OFL 1.1 の本文 (元のフォントのライセンス文のうち、今のライセンスのページ https://openfontlicense.org を指すもの。ほかの元のライセンス文とは改行と URL だけが違う)
OFL_SOURCE = ROOT / "fonts" / "NotoSansThaiLooped-OFL.txt"
OFL_START = "This Font Software is licensed under the SIL Open Font License, Version 1.1."


def ofl_text(font: TTFont) -> str:
    """フォントの著作権の欄 (名前の欄の 0 番) を「Copyright …」ごとに 1 行にし、OFL 1.1 の本文を続ける"""
    notice = font["name"].getDebugName(0)
    lines = re.split(r"(?<=\.) (?=Copyright )", notice)
    source = OFL_SOURCE.read_text(encoding="utf-8").replace("\r\n", "\n")
    return "\n".join(lines) + "\n\n" + source[source.index(OFL_START):]


def woff2(path: Path) -> bytes:
    font = TTFont(path)
    font.flavor = "woff2"
    out = io.BytesIO()
    font.save(out)
    return out.getvalue()


def package(base: Path, family: str, out_dir: Path) -> Path:
    stem = f"smpl{family}"
    variable = base / f"{stem}[wght].ttf"
    statics = [base / f"{stem}-{style}.ttf" for style in STYLES]
    for path in [variable, *statics]:
        if not path.exists():
            raise SystemExit(f"missing {path} (build it with tools/all.sh {family})")
    regular = TTFont(statics[STYLES.index("Regular")], lazy=True)
    version = f"{regular['head'].fontRevision:.3f}"
    stamp = datetime.fromtimestamp(statics[STYLES.index("Regular")].stat().st_mtime).timetuple()[:6]
    entries = [(f"{stem}/{variable.name}", variable.read_bytes())]
    entries += [(f"{stem}/static/{path.name}", path.read_bytes()) for path in statics]
    entries += [(f"{stem}/webfonts/{path.stem}.woff2", woff2(path)) for path in [variable, *statics]]
    entries.append((f"{stem}/OFL.txt", ofl_text(regular).encode("utf-8")))
    out = out_dir / f"{stem}-{version}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in entries:
            info = zipfile.ZipInfo(name, date_time=stamp)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data)
    return out


def main():
    base = Path(sys.argv[1])
    families = sys.argv[2:] or FAMILIES
    unknown = [f for f in families if f not in FAMILIES]
    if unknown:
        raise SystemExit(f"unknown family: {' '.join(unknown)} (choose from {' '.join(FAMILIES)})")
    out_dir = base / "dist"
    out_dir.mkdir(parents=True, exist_ok=True)
    for family in families:
        out = package(base, family, out_dir)
        print(f"wrote {out} ({out.stat().st_size // 1024} KB)", flush=True)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build index.html from src/ and fonts/. Run from anywhere: python3 tools/build.py
For work on one game: python3 tools/build.py --games chess --out shots/chess.html"""
import argparse, base64, hashlib, io, json, os, re, sys
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
read = lambda p: (ROOT / p).read_text(encoding="utf-8")
html, content, app = read("src/index.src.html"), read("src/content.js"), read("src/app.js")
ALL_GAMES = ["stack", "mahjong", "bigtwo", "chess", "tiengow"]  # the order of the list on the games page
args = argparse.ArgumentParser()
args.add_argument("--games", default=",".join(ALL_GAMES), help="which games to include, by id")
args.add_argument("--out", default="index.html")
args = args.parse_args()
games = [g for g in ALL_GAMES if g in args.games.split(",") and (ROOT / f"src/games/{g}.js").exists()]
shared = read("src/games/_shared.js")
game_js = {g: read(f"src/games/{g}.js") for g in games}
game_css = "\n".join(read(f"src/games/{g}.css") for g in games if (ROOT / f"src/games/{g}.css").exists())
# Each game has a script block of its own, so that a fault in one cannot stop the others or the stories.
# "use strict" keeps the functions inside a game's braces there; without it they replace the page's own of the same name.
blocks = "\n</script>\n<script>\n".join([shared, *('"use strict";\n' + js for js in game_js.values()), '"use strict";\n' + read("src/contacts.js")])
cal = json.dumps(json.loads(read("src/cal.json")), separators=(",", ":"), ensure_ascii=False)
wide = lambda s: {c for c in s if ord(c) > 0x2000}  # Chinese characters and punctuation

# Titles set in the poster font. The serial's title is added automatically;
# add any other new poster-font heading here.
POSTER = set("香港舊事每日一頁成語填字俗麻雀配對故民間電視劇猜看好遊戲疊牌打鋤大D中國象棋天九詩詞聯絡0123456789")
POSTER |= {c for t in re.findall(r'\n  title: "([^"]+)"', content) for c in t}
# Ming font: everything except story paragraphs, which use the phone's own font.
MING = wide(re.sub(r"p: \[.*?\]", "", content, flags=re.S)) | wide(app) | wide(blocks)

problems = []
def face(path, chars, family, weight, features):
    # Cutting a font down is the slow step. The result is kept in .cache/ under a name made from everything it depends on.
    key = hashlib.sha256((ROOT / path).read_bytes() + repr((sorted(chars), features)).encode()).hexdigest()[:24]
    kept = ROOT / ".cache" / f"{family}-{key}.woff2"
    if not kept.exists():
        data = cut(path, chars, features)
        if data is None:
            return ""
        kept.parent.mkdir(exist_ok=True)
        kept.with_suffix(f".{os.getpid()}").write_bytes(data)
        kept.with_suffix(f".{os.getpid()}").replace(kept)
    data = kept.read_bytes()
    print(f"{family}: {len(chars)} characters, {len(data) // 1024} KB")
    return ("@font-face{font-family:%s;font-weight:%s;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}"
            % (family, weight, base64.b64encode(data).decode()))


def cut(path, chars, features):
    font = TTFont(ROOT / path, recalcTimestamp=False)  # same input gives the same file
    have = font.getBestCmap()
    missing = sorted(c for c in chars if ord(c) not in have)
    if missing:
        problems.append(f"{path} has no glyph for: {''.join(missing)}")
        return None
    o = subset.Options()
    o.flavor, o.layout_features, o.name_IDs, o.hinting = "woff2", features, [], False
    s = subset.Subsetter(o)
    s.populate(unicodes=sorted(ord(c) for c in chars))
    s.subset(font)
    font.flavor = "woff2"
    buf = io.BytesIO()
    font.save(buf)
    return buf.getvalue()


V = ["vert", "vrt2", "kern"]
fonts = [face("fonts/lubrifont-tc.woff2", POSTER, "Lubri", 400, V),
         face("fonts/ming-hk-black.woff2", MING, "MingD", "600 900", V),
         face("fonts/bodoni-moda-500.woff2", set("0123456789"), "BodoniD", 500, ["*"])]
if problems:
    sys.exit("BUILD STOPPED\n" + "\n".join(problems))
icon = "data:image/png;base64," + base64.b64encode((ROOT / "src/icon.png").read_bytes()).decode()
out = html
for tag, value in {"FONTS": "\n".join(fonts), "CONTENT": content, "CAL": cal, "APP": app, "GAMES": blocks, "GAMECSS": game_css, "ICON": icon}.items():
    assert f"/*{tag}*/" in out, f"marker {tag} missing from src/index.src.html"
    out = out.replace(f"/*{tag}*/", value)
target = ROOT / args.out
target.parent.mkdir(parents=True, exist_ok=True)
part = target.with_suffix(f".{os.getpid()}")  # written beside it, then moved, so that nobody reads half a page
part.write_text(out, encoding="utf-8", newline="\n")
part.replace(target)
print(f"{args.out} written, games: {', '.join(games) or 'none'}, {len(out.encode()) // 1024} KB")

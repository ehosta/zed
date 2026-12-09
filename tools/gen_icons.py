#!/usr/bin/env python3
"""Generate the Sumi icon theme (Zed extension) in extensions/sumi-icons/.

Every icon is a single colored character (or two), no background, in a heavy
mincho, using the language's usual color translated to a traditional Japanese one:
  - katakana for languages: first mora of their Japanese name (C シ, C++ シプ, Python パ, Rust ラ,
    Java ジャ, Svelte ス, Vue ビ, YAML ヤ, TOML ト, Markdown マ), TypeScript 型 "type";
  - Latin only for universal symbols ({}, <>, 01) and a few letters (JS, Q, N, P, X);
  - hiragana:  font あ, shell し (シェル), .gitignore む (無, nothing);
  - katakana:  Docker ド, Go ゴ, database デ (データ), .env エ, KiCad キ;
  - radicals:  git 木 (tree of branches), k8s 舟 (boat, helmsman), lint 目 (eye),
               KiCad sheet 口 (frame), CSS 色 (color);
  - simple kanji for everything else (本 印 史 文 日 写 包 回 固 定 美 作 表 月 玉 ...).

Usage:  python3 tools/gen_icons.py
Characters are drawn as paths, so Zed needs no font. Glyph outlines are cached in
tools/glyphs.json; a new character needs the fonts below (SUMI_FONT, SUMI_SYMBOL_FONT).
"""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXT = ROOT / "extensions" / "sumi-icons"
CACHE = Path(__file__).resolve().parent / "glyphs.json"
FONT = os.environ.get("SUMI_FONT", "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc")
SYMBOL_FONT = os.environ.get("SUMI_SYMBOL_FONT", "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc")
SYMBOLS = set("{}<>$#+")  # drawn in a heavy sans: mincho hairlines vanish at 16 px

# ------------------------------------------------------------------ colors
# name: (dark variant, light variant)
COLORS = {
    "shu": ("#f0743a", "#c2410c"),        # 朱 vermilion
    "kaki": ("#f28c4e", "#c0561a"),       # 柿 persimmon
    "beni": ("#f05a70", "#c4122e"),       # 紅 crimson
    "kobai": ("#f08cad", "#bf4570"),      # 紅梅 plum blossom
    "sabi": ("#d4845c", "#9c4a28"),       # 錆 rust
    "bengara": ("#d66a52", "#8f2e14"),    # 弁柄 red ochre
    "yamabuki": ("#f0bf4e", "#946000"),   # 山吹 golden
    "kaba": ("#e0884a", "#a8541a"),       # 樺 birch bark
    "susutake": ("#bfa06e", "#6f5436"),   # 煤竹 smoked bamboo
    "matcha": ("#b5c46a", "#4c7612"),     # 抹茶
    "koke": ("#9bb85a", "#55691c"),       # 苔 moss
    "wakatake": ("#6cc996", "#1e7a4f"),   # 若竹 young bamboo
    "tokiwa": ("#1f7a52", "#0b6b3e"),     # 常磐 evergreen (PCB soldermask)
    "dou": ("#eaa66c", "#b0612a"),        # 銅 copper
    "asagi": ("#6cc3d6", "#0e6a8a"),      # 浅葱
    "kamenozoki": ("#9fdbe6", "#2b8aa0"), # 瓶覗
    "tsuyukusa": ("#4aa8e8", "#1f6fb0"),  # 露草 dayflower
    "mizu": ("#7ad0e8", "#1a7f9a"),       # 水
    "ruri": ("#5b8fe8", "#1e50a2"),       # 瑠璃 lapis
    "gunjou": ("#7d96e0", "#3c56a6"),     # 群青 ultramarine
    "edomurasaki": ("#a98ad8", "#6b4a9c"),# 江戸紫
    "fuji": ("#bf9ee8", "#7a45b0"),       # 藤 wisteria
    "tetsu": ("#5aa5a0", "#2b6263"),      # 鉄 iron
    "nibi": ("#8a93a6", "#6c7282"),       # 鈍 dull grey
    "sumi": ("#e8e2d4", "#1f2433"),       # 墨 / 生成
    "muted": ("#9aa1ae", "#555a69"),
}
PAPER = "#faf5ea"
INK = "#151821"


def col(name, mode):
    return COLORS[name][0 if mode == "dark" else 1]


def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def on(fill):
    """Engraving color: paper or ink, whichever reads better on the seal."""
    return PAPER if contrast(PAPER, fill) >= contrast(INK, fill) else INK


# ------------------------------------------------------------------ glyphs
_cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
_fonts = {}


def glyph(ch):
    sym = ch in SYMBOLS
    key = ("s:" if sym else "m:") + ch
    if key not in _cache:
        from fontTools.ttLib import TTCollection
        from fontTools.pens.svgPathPen import SVGPathPen
        from fontTools.pens.boundsPen import BoundsPen
        path = SYMBOL_FONT if sym else FONT
        if path not in _fonts:
            _fonts[path] = next(f for f in TTCollection(path).fonts if "JP" in f["name"].getDebugName(1))
        font = _fonts[path]
        gs = font.getGlyphSet()
        name = font.getBestCmap()[ord(ch)]
        sp, bp = SVGPathPen(gs), BoundsPen(gs)
        gs[name].draw(sp)
        gs[name].draw(bp)
        _cache[key] = {"d": sp.getCommands(), "adv": gs[name].width, "bounds": bp.bounds}
    return _cache[key]


def text(label, cx, cy, max_w, max_h, color, squeeze=0.8):
    """Label as filled paths fitted in a box centred on (cx, cy).
    Wide labels may be compressed horizontally down to `squeeze`."""
    gl = [glyph(c) for c in label]
    parts, x = [], 0.0
    xmin = ymin = 1e9
    xmax = ymax = -1e9
    for g in gl:
        b = g["bounds"]
        parts.append((g["d"], x))
        xmin, xmax = min(xmin, b[0] + x), max(xmax, b[2] + x)
        ymin, ymax = min(ymin, b[1]), max(ymax, b[3])
        x += g["adv"] * (1.25 if set(label) <= SYMBOLS else 0.92)
    w, h = xmax - xmin, ymax - ymin
    s = min(max_h / h, max_w / (w * squeeze))
    sx = min(s, max_w / w)
    return "".join(
        f'<path transform="translate({cx - (xmin + w / 2) * sx + ox * sx:.3f} {cy + (ymin + h / 2) * s:.3f}) '
        f'scale({sx:.5f} {-s:.5f})" d="{d}" fill="{color}"/>' for d, ox in parts)


# ------------------------------------------------------------------ drawing
SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">{}</svg>'


def letters(label, k):
    if label.endswith("+") and len(label) == 2:  # C+ / H+ : big letter, bold superscript plus
        return text(label[0], 6.3, 8.6, 10, 13, k) + text("+", 13, 3.9, 5.4, 5.4, k)
    if len(label) == 1:
        return text(label, 8, 8, 14, 14, k)
    return text(label, 8, 8.2, 15.4, 11, k)


# ------------------------------------------------------------------ icon set: key -> (color, label)
ICONS = {
    # languages: first katakana of their Japanese name (シー, パイソン, ラスト...), 型 "type" for TypeScript
    "asm": ("tetsu", "ア"), "c": ("gunjou", "シ"), "h": ("gunjou", "ヘ"),
    "cpp": ("edomurasaki", "シプ"), "hpp": ("edomurasaki", "ヘ"), "linker": ("tetsu", "リ"),
    "rust": ("sabi", "ラ"), "zig": ("yamabuki", "ジ"), "python": ("ruri", "パ"), "java": ("kaba", "ジャ"),
    "php": ("fuji", "ピ"), "typescript": ("ruri", "型"), "javascript": ("yamabuki", "JS"),
    "tsx": ("kamenozoki", "型"), "jsx": ("kamenozoki", "JS"), "dts": ("nibi", "型"),
    "svelte": ("shu", "ス"), "vue": ("wakatake", "ビ"), "html": ("kaki", "<>"), "sql": ("asagi", "Q"),
    "npm": ("beni", "N"), "pdf": ("beni", "P"), "markdown": ("sumi", "マ"), "binary": ("tetsu", "01"),
    # data formats: Latin letters
    "json": ("yamabuki", "{}"), "yaml": ("beni", "ヤ"), "toml": ("bengara", "ト"), "xml": ("kaki", "X"),
    # hiragana
    "font": ("sumi", "あ"), "shell": ("koke", "し"), "gitignore": ("nibi", "む"),
    # katakana
    "docker": ("tsuyukusa", "ド"), "go": ("mizu", "ゴ"), "database": ("asagi", "デ"), "env": ("shu", "エ"),
    "kicad": ("dou", "キ"),
    # radicals
    "git": ("shu", "木"), "k8s": ("ruri", "舟"), "lint": ("fuji", "目"), "css": ("asagi", "色"),
    "scss": ("kobai", "色"), "kicad_wks": ("dou", "口"),
    # simple kanji
    "lua": ("gunjou", "月"), "ruby": ("beni", "玉"), "fish": ("koke", "魚"), "csv": ("matcha", "表"),
    "make": ("susutake", "作"), "cmake": ("tetsu", "作"), "ci": ("fuji", "回"), "lock": ("nibi", "固"),
    "ini": ("nibi", "定"), "editorconfig": ("nibi", "定"), "tsconfig": ("ruri", "定"), "clang": ("gunjou", "定"),
    "prettier": ("fuji", "美"), "archive": ("susutake", "包"), "image": ("kobai", "写"),
    "readme": ("asagi", "本"), "license": ("beni", "印"), "changelog": ("matcha", "史"),
    "text": ("nibi", "文"), "log": ("susutake", "日"),
    # KiCad: copper
    "kicad_sch": ("dou", "図"), "kicad_pcb": ("dou", "板"), "kicad_sym": ("dou", "記"),
    "kicad_mod": ("dou", "足"), "kicad_dru": ("dou", "正"), "kicad_lib": ("wakatake", "本"),
    "gerber": ("dou", "版"), "drill": ("dou", "穴"), "step": ("dou", "立"), "kicad_bak": ("nibi", "古"),
}

SUFFIXES = {
    "asm": "asm s S nasm inc a51", "c": "c", "h": "h", "cpp": "cpp cc cxx c++ ipp tpp", "hpp": "hpp hh hxx h++ inl",
    "linker": "ld lds", "rust": "rs", "go": "go", "zig": "zig zon", "python": "py pyi pyw ipynb", "java": "java",
    "lua": "lua", "ruby": "rb", "php": "php", "typescript": "ts mts cts", "javascript": "js mjs cjs",
    "tsx": "tsx", "jsx": "jsx", "dts": "d.ts d.mts", "html": "html htm xhtml", "css": "css", "scss": "scss sass",
    "svelte": "svelte", "vue": "vue", "shell": "sh bash zsh ksh", "fish": "fish", "sql": "sql",
    "make": "mk mak", "cmake": "cmake", "json": "json jsonc json5", "yaml": "yaml yml", "toml": "toml",
    "xml": "xml xsd svg", "csv": "csv tsv", "env": "env", "ini": "ini cfg conf properties",
    "lock": "lock", "database": "db sqlite sqlite3", "markdown": "md mdx markdown", "text": "txt",
    "log": "log", "pdf": "pdf", "archive": "zip tar gz tgz xz bz2 zst 7z rar", "font": "ttf otf woff woff2",
    "binary": "bin elf hex o a so out exe dll img uf2", "image": "png jpg jpeg gif webp bmp ico avif",
    "k8s": "k8s.yaml k8s.yml",
    "kicad": "kicad_pro kicad_prl kicad_jobset pro", "kicad_sch": "kicad_sch sch",
    "kicad_pcb": "kicad_pcb", "kicad_sym": "kicad_sym lib", "kicad_mod": "kicad_mod pretty",
    "kicad_dru": "kicad_dru", "kicad_wks": "kicad_wks", "step": "step stp wrl",
    "gerber": "gbr gtl gbl gto gbo gts gbs gtp gbp gko gm1 gml g1 g2 g3 g4 gbrjob",
    "drill": "drl xln exc", "kicad_bak": "kicad_sch-bak kicad_pcb-bak kicad_pro-bak lck",
}

STEMS = {
    "make": "Makefile makefile GNUmakefile", "cmake": "CMakeLists.txt",
    "docker": "Dockerfile dockerfile Containerfile .dockerignore docker-compose.yml docker-compose.yaml compose.yml compose.yaml",
    "k8s": "kustomization.yaml kustomization.yml Chart.yaml values.yaml helmfile.yaml skaffold.yaml",
    "ci": ".gitlab-ci.yml .travis.yml Jenkinsfile .woodpecker.yml",
    "git": ".gitattributes .gitmodules .gitkeep", "gitignore": ".gitignore",
    "tsconfig": "tsconfig.json jsconfig.json", "npm": "package.json .npmrc",
    "lock": "package-lock.json pnpm-lock.yaml yarn.lock bun.lockb Cargo.lock",
    "lint": ".eslintrc .eslintrc.json .eslintrc.js eslint.config.js eslint.config.mjs",
    "prettier": ".prettierrc .prettierrc.json .prettierignore prettier.config.js",
    "clang": ".clang-format .clang-tidy .clangd compile_commands.json compile_flags.txt",
    "editorconfig": ".editorconfig", "env": ".env .env.local .env.example",
    "readme": "README README.md README.txt readme.md", "license": "LICENSE LICENSE.md LICENSE.txt COPYING",
    "changelog": "CHANGELOG CHANGELOG.md", "kicad_lib": "fp-lib-table sym-lib-table",
    "kicad_bak": "fp-info-cache", "shell": ".bashrc .zshrc .profile", "fish": "config.fish",
}

# folder name -> color
FOLDERS = {
    "src": "ruri", "source": "ruri", "include": "gunjou", "inc": "gunjou", "lib": "fuji", "libs": "fuji",
    "test": "matcha", "tests": "matcha", "__tests__": "matcha", "spec": "matcha",
    "docs": "asagi", "doc": "asagi", "assets": "kobai", "images": "kobai", "img": "kobai",
    "public": "asagi", "static": "asagi", "components": "shu", "routes": "shu", "pages": "shu",
    "scripts": "koke", "bin": "tetsu", "tools": "susutake", "config": "fuji", ".config": "fuji",
    ".git": "shu", ".github": "sumi", "workflows": "fuji", ".vscode": "tsuyukusa", ".zed": "shu",
    "node_modules": "yamabuki", "build": "nibi", "dist": "nibi", "out": "nibi", "target": "nibi", "obj": "nibi",
    "k8s": "ruri", "kubernetes": "ruri", "helm": "ruri", "charts": "ruri", "manifests": "ruri",
    "docker": "tsuyukusa", ".docker": "tsuyukusa", "themes": "fuji", "extensions": "fuji",
    "footprints": "tokiwa", "symbols": "tokiwa", "3dmodels": "tokiwa", "gerbers": "tokiwa", "gerber": "tokiwa",
    "fab": "tokiwa", "production": "tokiwa", "hardware": "tokiwa", "pcb": "tokiwa", "kicad": "tokiwa",
    "firmware": "tetsu", "drivers": "tetsu", "boot": "tetsu", "kernel": "tetsu",
}


def icon_svg(key, mode):
    c, label = ICONS[key]
    return SVG.format(letters(label, col(c, mode)))


def folder_svg(c, mode, open_):
    k = col(c, mode)
    if open_:
        body = (f'<path d="M1.5 12.5 V4 a1 1 0 0 1 1-1 H6 L7.4 4.4 H12.5 a1 1 0 0 1 1 1 V6.6" fill="none" stroke="{k}" stroke-width="1.1" stroke-linejoin="round"/>'
                f'<path d="M1.5 12.5 L3.4 7.2 a1 1 0 0 1 0.95-0.6 H14.6 L12.6 12.5 Z" fill="{k}" fill-opacity="0.3" stroke="{k}" stroke-width="1.1" stroke-linejoin="round"/>')
    else:
        body = (f'<path d="M1.5 12 V4 a1 1 0 0 1 1-1 H6 L7.4 4.4 H13.5 a1 1 0 0 1 1 1 V12 a1 1 0 0 1-1 1 H2.5 a1 1 0 0 1-1-1 Z" '
                f'fill="{k}" fill-opacity="0.22" stroke="{k}" stroke-width="1.1" stroke-linejoin="round"/>')
    if c != "muted":  # small seal stamped in the corner of named folders
        body += f'<rect x="10.2" y="9.2" width="4.6" height="4.6" rx="0.8" fill="{k}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">{body}</svg>'


def default_svg(mode):
    k = col("muted", mode)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">'
            f'<path d="M3.5 1.5 H9.5 L12.5 4.5 V14.5 H3.5 Z" fill="{k}" fill-opacity="0.15" stroke="{k}" '
            f'stroke-width="1.1" stroke-linejoin="round"/><path d="M9.5 1.5 V4.5 H12.5" fill="none" stroke="{k}" '
            f'stroke-width="1.1" stroke-linejoin="round"/><path d="M5.6 8 H10.4 M5.6 10.6 H9" stroke="{k}" '
            'stroke-width="1" stroke-linecap="round"/></svg>')


def build():
    themes = []
    for mode, name in (("dark", "Sumi Icons Dark"), ("light", "Sumi Icons Light")):
        d = EXT / "icons" / mode
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("*.svg"):
            old.unlink()
        rel = f"./icons/{mode}"
        file_icons = {}
        for key in ICONS:
            (d / f"{key}.svg").write_text(icon_svg(key, mode))
            file_icons[key] = {"path": f"{rel}/{key}.svg"}
        (d / "default.svg").write_text(default_svg(mode))
        file_icons["default"] = {"path": f"{rel}/default.svg"}
        for c in set(FOLDERS.values()) | {"muted"}:
            (d / f"folder-{c}.svg").write_text(folder_svg(c, mode, False))
            (d / f"folder-{c}-open.svg").write_text(folder_svg(c, mode, True))

        def fld(c):
            return {"collapsed": f"{rel}/folder-{c}.svg", "expanded": f"{rel}/folder-{c}-open.svg"}

        themes.append({
            "name": name,
            "appearance": mode,
            "directory_icons": fld("muted"),
            "named_directory_icons": {n: fld(c) for n, c in FOLDERS.items()},
            "file_stems": {s: k for k, v in STEMS.items() for s in v.split()},
            "file_suffixes": {s: k for k, v in SUFFIXES.items() for s in v.split()},
            "file_icons": file_icons,
        })
    (EXT / "icon_themes").mkdir(parents=True, exist_ok=True)
    (EXT / "icon_themes" / "sumi-icons.json").write_text(json.dumps({
        "$schema": "https://zed.dev/schema/icon_themes/v0.3.0.json",
        "name": "Sumi Icons",
        "author": "Elouann",
        "themes": themes,
    }, indent=2, ensure_ascii=False) + "\n")
    (EXT / "extension.toml").write_text(
        'id = "sumi-icons"\nname = "Sumi Icons"\nversion = "0.4.0"\nschema_version = 1\n'
        'authors = ["Elouann"]\ndescription = "Japanese seal (hanko) file icons matching the Sumi theme."\n'
        'repository = "https://github.com/ehosta/zed"\n')
    used = {ch for _, label in ICONS.values() for ch in label}
    CACHE.write_text(json.dumps({k: v for k, v in _cache.items() if k[2:] in used}, ensure_ascii=False))
    print(f"wrote {len(ICONS)} icons x 2 in {EXT}")


if __name__ == "__main__":
    build()

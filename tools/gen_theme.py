#!/usr/bin/env python3
"""Generate themes/sumi.json from the two palettes below.

Edit a palette, then run:  python3 tools/gen_theme.py
Colors come from the traditional Japanese palette (nihon no dentou-iro),
adjusted for screen contrast.
"""
import json
from pathlib import Path

# ---------------------------------------------------------------- palettes
KON = {  # 紺 deep indigo night, livelier accents
    "appearance": "dark",
    "bg": "#131722",
    "bg_alt": "#171c28",
    "surface": "#1e2433",
    "elevated": "#252c3d",
    "line": "#2f3749",
    "fg": "#e8e2d4",
    "fg_muted": "#9aa1ae",
    "fg_faint": "#646c7c",
    "accent": "#f0743a",
    "ai": "#6cc3d6",
    "matcha": "#b5c46a",
    "yamabuki": "#f0bf4e",
    "fuji": "#bf9ee8",
    "sakura": "#f2a2b0",
    "nezumi": "#76819a",    # 鈍色 nibi-iro, blue-gray
    "beni": "#f05a70",
    "operator": "#f0743a",
}

KINARI = {  # 生成 warm unbleached paper, indigo ink
    "appearance": "light",
    "bg": "#f3ecdc",
    "bg_alt": "#faf5ea",
    "surface": "#ece3cf",
    "elevated": "#fffdf7",
    "line": "#ddd1b8",
    "fg": "#1f2433",
    "fg_muted": "#555a69",
    "fg_faint": "#80828c",
    "accent": "#c2410c",
    "ai": "#0e6a8a",
    "matcha": "#4c7612",
    "yamabuki": "#946000",
    "fuji": "#7a45b0",
    "sakura": "#b5395a",
    "nezumi": "#6c7282",
    "beni": "#c4122e",
    "operator": "#c2410c",
}


def a(hex_color: str, alpha: int) -> str:
    """Append an alpha channel (0-255) to a #rrggbb color."""
    return f"{hex_color}{alpha:02x}"


def style(p: dict) -> dict:
    dark = p["appearance"] == "dark"
    s = {
        "accents": [a(p[k], 0x99) for k in ("ai", "matcha", "yamabuki", "fuji", "sakura", "accent")],
        "background": p["bg"],
        "border": p["line"],
        "border.variant": a(p["line"], 0x99),
        "border.focused": a(p["accent"], 0xcc),
        "border.selected": a(p["accent"], 0x80),
        "border.transparent": "#00000000",
        "border.disabled": a(p["line"], 0x66),
        "surface.background": p["bg"],
        "elevated_surface.background": p["elevated"],
        "element.background": p["surface"],
        "element.hover": a(p["line"], 0xb3),
        "element.active": a(p["accent"], 0x33),
        "element.selected": a(p["line"], 0xe6),
        "element.disabled": a(p["line"], 0x4d),
        "drop_target.background": a(p["accent"], 0x26),
        "ghost_element.background": "#00000000",
        "ghost_element.hover": a(p["line"], 0x99),
        "ghost_element.active": a(p["accent"], 0x26),
        "ghost_element.selected": a(p["line"], 0xcc),
        "ghost_element.disabled": a(p["line"], 0x4d),
        "text": p["fg"],
        "text.muted": p["fg_muted"],
        "text.placeholder": p["fg_faint"],
        "text.disabled": a(p["fg_faint"], 0x99),
        "text.accent": p["accent"],
        "icon": p["fg"],
        "icon.muted": p["fg_muted"],
        "icon.disabled": a(p["fg_faint"], 0x99),
        "icon.placeholder": p["fg_faint"],
        "icon.accent": p["accent"],
        "status_bar.background": p["bg"],
        "title_bar.background": p["bg"],
        "title_bar.inactive_background": p["bg"],
        "toolbar.background": p["bg_alt"],
        "tab_bar.background": p["bg"],
        "tab.inactive_background": p["bg"],
        "tab.active_background": p["bg_alt"],
        "search.match_background": a(p["yamabuki"], 0x40),
        "panel.background": p["bg"],
        "panel.focused_border": a(p["accent"], 0x99),
        "pane.focused_border": a(p["accent"], 0x66),
        "pane_group.border": p["line"],
        "scrollbar.thumb.background": a(p["fg_faint"], 0x40),
        "scrollbar.thumb.hover_background": a(p["fg_faint"], 0x80),
        "scrollbar.thumb.border": "#00000000",
        "scrollbar.track.background": "#00000000",
        "scrollbar.track.border": "#00000000",
        "editor.foreground": p["fg"],
        "editor.background": p["bg_alt"],
        "editor.gutter.background": p["bg_alt"],
        "editor.subheader.background": p["surface"],
        "editor.active_line.background": a(p["line"], 0x59 if dark else 0x73),
        "editor.highlighted_line.background": a(p["line"], 0x80),
        "editor.line_number": a(p["fg_faint"], 0xb3),
        "editor.active_line_number": p["accent"],
        "editor.invisible": a(p["fg_faint"], 0x66),
        "editor.wrap_guide": a(p["line"], 0x80),
        "editor.active_wrap_guide": p["line"],
        "editor.indent_guide": a(p["line"], 0x99),
        "editor.indent_guide_active": p["line"],
        "editor.document_highlight.read_background": a(p["ai"], 0x26),
        "editor.document_highlight.write_background": a(p["accent"], 0x26),
        "editor.document_highlight.bracket_background": a(p["ai"], 0x33),
        "link_text.hover": p["ai"],
        "terminal.background": p["bg_alt"],
        "terminal.foreground": p["fg"],
        "terminal.bright_foreground": p["fg"],
        "terminal.dim_foreground": p["fg_muted"],
    }
    ansi = {
        "black": p["line"] if dark else p["fg"],
        "red": p["beni"],
        "green": p["matcha"],
        "yellow": p["yamabuki"],
        "blue": p["ai"],
        "magenta": p["fuji"],
        "cyan": p["ai"],
        "white": p["fg"] if dark else p["fg_faint"],
    }
    for name, col in ansi.items():
        s[f"terminal.ansi.{name}"] = col
        s[f"terminal.ansi.bright_{name}"] = col
        s[f"terminal.ansi.dim_{name}"] = a(col, 0xb3)
    s["terminal.ansi.bright_black"] = p["fg_faint"]

    def status(key, col):
        s[key] = col
        s[f"{key}.background"] = a(col, 0x1f)
        s[f"{key}.border"] = a(col, 0x66)

    for key, col in {
        "conflict": p["yamabuki"], "created": p["matcha"], "deleted": p["beni"],
        "error": p["beni"], "hidden": p["fg_faint"], "hint": p["nezumi"],
        "ignored": p["fg_faint"], "info": p["ai"], "modified": p["yamabuki"],
        "predictive": p["fg_faint"], "renamed": p["ai"], "success": p["matcha"],
        "unreachable": p["fg_faint"], "warning": p["yamabuki"],
    }.items():
        status(key, col)
    s["version_control.added"] = p["matcha"]
    s["version_control.modified"] = p["yamabuki"]
    s["version_control.deleted"] = p["beni"]

    s["players"] = [
        {"cursor": p[k], "background": p[k], "selection": a(p[k], 0x33 if dark else 0x2e)}
        for k in ("accent", "ai", "matcha", "fuji", "yamabuki", "sakura")
    ]

    def sx(col, italic=False, bold=False):
        d = {"color": col}
        if italic:
            d["font_style"] = "italic"
        if bold:
            d["font_weight"] = 700
        return d

    s["syntax"] = {
        "keyword": sx(p["accent"]),
        "preproc": sx(p["accent"]),
        "function": sx(p["ai"]),
        "function.method": sx(p["ai"]),
        "constructor": sx(p["yamabuki"]),
        "type": sx(p["yamabuki"]),
        "enum": sx(p["yamabuki"]),
        "variant": sx(p["fuji"]),
        "string": sx(p["matcha"]),
        "string.escape": sx(p["sakura"]),
        "string.regex": sx(p["sakura"]),
        "string.special": sx(p["sakura"]),
        "string.special.symbol": sx(p["fuji"]),
        "constant": sx(p["fuji"]),
        "number": sx(p["fuji"]),
        "boolean": sx(p["fuji"]),
        "property": sx(p["fg"]),
        "attribute": sx(p["sakura"]),
        "tag": sx(p["accent"]),
        "label": sx(p["sakura"]),
        "variable": sx(p["fg"]),
        "variable.special": sx(p["sakura"], italic=True),
        "comment": sx(p["nezumi"], italic=True),
        "comment.doc": sx(p["nezumi"], italic=True),
        "operator": sx(p.get("operator", p["fg_muted"])),
        "punctuation": sx(p["fg_muted"]),
        "punctuation.bracket": sx(p["fg_muted"]),
        "punctuation.delimiter": sx(p["fg_muted"]),
        "punctuation.list_marker": sx(p["accent"]),
        "punctuation.special": sx(p["sakura"]),
        "embedded": sx(p["fg"]),
        "title": sx(p["accent"], bold=True),
        "emphasis": sx(p["ai"], italic=True),
        "emphasis.strong": sx(p["accent"], bold=True),
        "link_text": sx(p["ai"]),
        "link_uri": sx(p["ai"], italic=True),
        "text.literal": sx(p["matcha"]),
        "hint": sx(p["nezumi"], italic=True),
        "predictive": sx(p["fg_faint"], italic=True),
        "primary": sx(p["fg"]),
    }
    return s


theme = {
    "$schema": "https://zed.dev/schema/themes/v0.2.0.json",
    "name": "Sumi",
    "author": "Elouann",
    "themes": [
        {"name": "Sumi Kon", "appearance": "dark", "style": style(KON)},
        {"name": "Sumi Kinari", "appearance": "light", "style": style(KINARI)},
    ],
}

out = Path(__file__).resolve().parent.parent / "themes" / "sumi.json"
out.write_text(json.dumps(theme, indent=2, ensure_ascii=False) + "\n")
print(f"wrote {out}")

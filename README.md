# Zed config

Personal Zed configuration: settings, keymap and the **Sumi** theme
(紺 Kon dark / 生成 Kinari light), based on traditional Japanese colors.

## Install

Clone the repo directly as Zed's config folder.

```sh
# Flatpak
git clone https://github.com/ehosta/zed ~/.var/app/dev.zed.Zed/config/zed

# Native install (Linux / macOS)
git clone https://github.com/ehosta/zed ~/.config/zed
```

If the folder already exists, move it aside first (`mv zed zed.old`).

Update on any machine: `git pull` in that folder. Zed reloads settings and themes on its own.

## Requirements

- Fonts: **CommitMono** (buffer) and **Jost** (UI). Zed falls back to its default font if they are missing.
- `fish` for the integrated terminal.

## Icons

`extensions/sumi-icons` is a Zed extension. Every icon is plain text: one or two
characters in a heavy mincho, colored with the language's usual color translated to
a traditional Japanese color. No background, no pictograms.

| Kind | Characters |
|------|------------|
| Katakana (languages) | first mora of the Japanese name: C シ, C++ シプ, headers ヘ (in the color of their language), asm ア, linker リ, Rust ラ, Python パ, PHP ピ, Zig ジ, Java ジャ, Svelte ス, Vue ビ, YAML ヤ, TOML ト, Markdown マ; TypeScript 型 "type" |
| Latin | universal symbols and a few letters: `{}`, `<>`, `01`, JS, Q (SQL), N (npm), P (PDF), X (XML) |
| Hiragana | font あ, shell し, `.gitignore` む (無 "nothing") |
| Katakana | Docker ド, Go ゴ, database デ (データ), `.env` エ, KiCad project キ |
| Radicals | git 木 (tree), k8s 舟 (boat), lint 目 (eye), CSS 色 (color), KiCad sheet 口 (frame) |
| Simple kanji | README 本, LICENSE 印, CHANGELOG 史, `.txt` 文, `.log` 日, images 写, archives 包, CI 回, lockfiles 固, config 定, prettier 美, Make 作, CSV 表, Lua 月, Ruby 玉, fish 魚 |
| KiCad (copper) | schematic 図, PCB 板, symbol 記, footprint 足, rules 正, Gerber 版, drill 穴, 3D 立, backup 古 |

Install once per machine: command palette, `zed: install dev extension`, then pick
`extensions/sumi-icons` in this folder. After a `git pull` that changes icons, click
**Rebuild** on the extension in `zed: extensions` if they do not refresh on their own.

To add an icon or a file type, edit `ICONS`, `SUFFIXES`, `STEMS` or `FOLDERS` in
`tools/gen_icons.py`, then run `python3 tools/gen_icons.py`. A label using a new
character needs the fonts listed at the top of the script.

## Theme

| Role       | Color         | Kon       | Kinari    |
|------------|---------------|-----------|-----------|
| Keywords   | 朱 shu        | `#f0743a` | `#c2410c` |
| Functions  | 浅葱 asagi    | `#6cc3d6` | `#0e6a8a` |
| Strings    | 抹茶 matcha   | `#b5c46a` | `#4c7612` |
| Types      | 山吹 yamabuki | `#f0bf4e` | `#946000` |
| Constants  | 藤 fuji       | `#bf9ee8` | `#7a45b0` |
| Attributes | 桜 sakura     | `#f2a2b0` | `#b5395a` |
| Comments   | 鈍 nibi       | `#76819a` | `#6c7282` |

To adjust colors, edit the palettes in `tools/gen_theme.py`, then:

```sh
python3 tools/gen_theme.py
```

Never edit `themes/sumi.json` by hand: it is overwritten by the generator.

# Lisu Unicode Keyboard for macOS 27

A native macOS keyboard layout for the Lisu (Fraser) script, based on the
official Unicode CLDR mapping and verified on **macOS 27.0 (26A428)**.

| Input source name | CLDR source | Windows equivalent |
| --- | --- | --- |
| `Lisu Unicode (Basic)` | `lis-t-k0-windows` | Lisu (Basic), `kbdlisub.dll` |

All files in this project live in this folder. Paths below are relative to it.

## Download

Get the ready-to-run installer from the
[**v1.0 release**](https://github.com/Gwasi/lisu-unicode-keyboard/releases/tag/v1.0):
`LisuUnicodeKeyboard.pkg`.

## About the macOS warning

When you select this input source in System Settings, macOS may show:

> Installed Input Source — The developer can access anything you type with this
> input source. This could include sensitive information such as your credit card
> number or home address.

This is a **generic Apple warning** shown for every third-party input source,
including plain `.keylayout` files and Ukelele bundles. It describes what an
input source *could* do, not what this one does.

`LisuUnicodeBasic.keylayout` is a static XML key map: virtual key codes → Unicode
characters. It contains **no executable code, no scripts, no network access, no
telemetry, and no keystroke logging**. Its complete source is in this repository
(`LisuUnicodeBasic.keylayout` and `build_lisu_layouts.py`), so you can verify it
yourself.

macOS shows the keyboard preview only for layouts signed by Apple, which is why
this layout shows the warning instead. The full key maps are pictured below and
in `docs/`.

## Keyboard layout

![Lisu Unicode (Basic) base layer](docs/keyboard-basic-base.png)

![Lisu Unicode (Basic) Shift layer](docs/keyboard-basic-shift.png)

The Fraser alphabet intentionally uses capital-Latin-like shapes, so some Lisu
letters resemble the Latin key labels. The large colored glyph is the character
that is typed; the small gray label is the physical key.

## Files

- `LisuUnicodeBasic.keylayout` — source layout (UTF-8 XML).
- `LisuUnicode.icns` — menu-bar input-source icon: a gray rounded-square badge with a white `ꓯ` (U+A4EF, Lisu letter AE), the upside-down A glyph. The installer names it `LisuUnicodeBasic.icns`.
- `make_lisu_icon.py`, `LisuIcons.iconset/` — icon source and renderer (uses Apple's bundled Noto Sans Lisu).
- `make_layout_images.py`, `docs/` — generator and PNG diagrams of both key layers.
- `build_lisu_layouts.py` — regenerates the layout from the embedded CLDR table.
- `verify_lisu_layouts.swift` — native test: registers the layout with Text Input Services and checks key translations through `UCKeyTranslate`.
- `make_installer_art.py`, `build_installer.sh`, `installer/` — installer sources.
- `LisuUnicodeKeyboard.pkg` — the built installer.
- `LisuKeyboard-original-2020.keylayout.bak` — backup of the older Ukelele layout, kept for reference only.

## Installer

`LisuUnicodeKeyboard.pkg` is a branded macOS installer built with `pkgbuild` +
`productbuild`. It installs one layout and its icon into `/Library/Keyboard Layouts`
(all users), adds an `Uninstall.command` and README in
`/Library/Application Support/Lisu Keyboard/`, and shows custom light/dark
backgrounds plus Welcome, Read Me, License and Conclusion screens.

Build it with:

```sh
python3 build_lisu_layouts.py          # regenerates + XML check
python3 make_lisu_icon.py && iconutil -c icns -o LisuUnicode.icns LisuIcons.iconset
python3 make_installer_art.py          # light/dark branded backgrounds
python3 make_layout_images.py          # docs/keyboard-basic-*.png
sh build_installer.sh                  # component pkg -> LisuUnicodeKeyboard.pkg
```

The package is **unsigned**; if Gatekeeper warns, right-click the `.pkg` and choose **Open**.

## Enable after installing

1. **System Settings → Keyboard → Text Input → Edit…** (input sources).
2. Click **+**, choose **Others**, then select `Lisu Unicode (Basic)`.
3. Alternatively, enable it from the input menu in the menu bar.
4. If it does not appear immediately, log out and back in (macOS scans
   `Keyboard Layouts` at login).

## Typing

- Unshifted keys type the base layer; **Shift** types the second layer (vowels, tone marks,
  punctuation). This matches CLDR's `shift+caps?` layer.
- Lisu is unicameral, so **Caps Lock is inert** — it does not change output.
- **Option+Space** also inserts a space; **Command+Space** and **Control+Space** are
  left empty so Spotlight and input-source switching keep working.
- **Delete (Backspace)**, **Forward Delete (Fn+Delete)**, **Escape**, the arrow keys,
  **Home/End** and **Page Up/Down** emit their standard control characters on every
  layer, so editing and navigation work while the Lisu layout is active.
- The layout covers **all 48 Lisu characters** U+A4D0–U+A4FF, plus the modifier
  letters `ʼ` (U+02BC) and `ˍ` (U+02CD) and the two-tone sequences
  `ꓹꓼ` and `ꓸꓼ` (`maxout="2"`).

## Mapping — Lisu Unicode (Basic)

| Key row | Base layer | Shift layer |
| --- | --- | --- |
| `` ` `` 1…0 - = | `` ` `` 1 2 3 4 5 6 7 8 9 0 ‐ ꓿ | `~` `!` `@` `#` `$` `%` `^` `&` `*` `(` `)` `_` `+` |
| Q…P [ ] | `Q` ꓪ ꓰ ꓣ ꓔ ꓬ ꓴ ꓲ ꓳ ꓑ `[` `]` | — ꓹꓼ ꓱ ꓤ ꓕ ꓻ ꓵ ꓾ ˍ ꓒ `{` `}` |
| A…L ; ' \\ | ꓮ ꓢ ꓓ ꓝ ꓖ ꓧ ꓙ ꓗ ꓡ ꓼ ʼ \\ | ꓯ ꓸꓼ ꓷ ꓞ ꓨ ꓺ ꓩ ꓘ ꓶ ꓽ `"` `\|` |
| \\ Z…M , . / | \\ ꓜ ꓫ ꓚ ꓦ ꓐ ꓠ ꓟ `,` `.` `/` | `\|` — — ꓛ ꓥ ꓭ — — `<` `>` `?` |

`—` means the CLDR layout leaves that shifted key unmapped.

## Verify

```sh
python3 build_lisu_layouts.py        # regenerate + structural XML check
swift verify_lisu_layouts.swift      # native UCKeyTranslate test
```

The layout is XML 1.1 because control-character references such as Backspace
(`&#x0008;`) are not allowed in XML 1.0; `xmllint` does not support XML 1.1,
so use the checks above instead.

## License

Copyright (c) 2026 Gwa Si. Free to use, free to distribute, no reselling.
See `LICENSE.txt` in this folder and the installer's License screen.

## Sources

- Apple, [Technical Note TN2056: Installable Keyboard Layouts](https://developer.apple.com/library/archive/technotes/tn2056/_index.html) — XML format, key maps, modifiers, installation paths.
- Apple, [UCKeyTranslate](https://developer.apple.com/documentation/coreservices/1390584-uckeytranslate) — key code + modifier → Unicode translation.
- Unicode CLDR 43, [Lisu (Basic)](https://github.com/unicode-org/cldr/blob/release-43/keyboards/windows/lis-t-k0-windows.xml).
- Unicode 18.0, [Lisu block U+A4D0–U+A4FF](https://www.unicode.org/Public/18.0.0/charts/PDF/UA4D0.pdf).
- [SIL Lisu Basic keyboard (Keyman)](https://keyman.com/keyboards/sil_lisu_basic).

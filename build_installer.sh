#!/bin/sh
# Build a branded macOS installer for the Lisu Unicode (Basic) keyboard layout.
# Usage: sh build_installer.sh
set -e

cd "$(dirname "$0")"
ROOT=$(pwd)
BUILD="$ROOT/installer"
PKGROOT="$BUILD/pkgroot"
RES="$BUILD/Resources"
LAYOUTS="$PKGROOT/Library/Keyboard Layouts"
SUPPORT="$PKGROOT/Library/Application Support/Lisu Keyboard"

echo "==> Preparing payload"
rm -rf "$PKGROOT"
mkdir -p "$LAYOUTS" "$SUPPORT"

# Use cat rather than cp so system xattrs (com.apple.provenance) are not
# packed as AppleDouble (._) files.
cat LisuUnicodeBasic.keylayout > "$LAYOUTS/LisuUnicodeBasic.keylayout"
cat LisuUnicode.icns > "$LAYOUTS/LisuUnicodeBasic.icns"

cat > "$SUPPORT/README.txt" <<'EOF'
Lisu Unicode Keyboard for macOS 27
==================================

Installed files:
  /Library/Keyboard Layouts/LisuUnicodeBasic.keylayout
  /Library/Keyboard Layouts/LisuUnicodeBasic.icns

Enable the layout:
  System Settings > Keyboard > Text Input > Edit... > + > Others
  Select "Lisu Unicode (Basic)".
  Then select it from the menu bar input menu (icon: upside-down A, ꓯ).
  If it does not appear, log out and back in once.

Typing:
  Unshifted = base layer (consonants)
  Shift     = vowels, tone marks, punctuation
  Caps Lock = inert (Lisu has no case)

Mappings: Unicode CLDR 43 (lis-t-k0-windows).
Unicode block: U+A4D0..U+A4FF (48 characters).

Uninstall:
  Run "Uninstall.command" in this folder, then log out and back in.

License: Copyright (c) 2026 Gwa Si. Free to use, free to distribute,
no reselling. See the installer's License screen.
EOF

cat > "$SUPPORT/Uninstall.command" <<'EOF'
#!/bin/sh
set -e
rm -f "/Library/Keyboard Layouts/LisuUnicodeBasic.keylayout" \
      "/Library/Keyboard Layouts/LisuUnicodeBasic.icns"
rm -rf "/Library/Application Support/Lisu Keyboard"
echo "Lisu Unicode Keyboard removed. Log out and back in to clear the input menu."
EOF
chmod 755 "$SUPPORT/Uninstall.command"

echo "==> Creating component package"
pkgbuild --root "$PKGROOT" \
         --identifier org.lisu.keyboard.layouts \
         --version 1.0 \
         --install-location / \
         --ownership recommended \
         "$BUILD/component.pkg"

echo "==> Writing distribution definition"
cat > "$BUILD/distribution.xml" <<'EOF'
<?xml version="1.0" encoding="utf-8"?>
<installer-gui-script minSpecVersion="2">
    <title>Lisu Unicode Keyboard</title>
    <organization>org.lisu.keyboard</organization>
    <background file="background.png" mime-type="image/png" scaling="tofit" alignment="center"/>
    <background-darkAqua file="background-darkAqua.png" mime-type="image/png" scaling="tofit" alignment="center"/>
    <welcome file="welcome.html" mime-type="text/html"/>
    <readme file="readme.html" mime-type="text/html"/>
    <license file="license.html" mime-type="text/html"/>
    <conclusion file="conclusion.html" mime-type="text/html"/>
    <options customize="never" require-scripts="false" rootVolumeOnly="true"/>
    <domains enable_localSystem="true"/>
    <choices-outline>
        <line choice="default">
            <line choice="org.lisu.keyboard.layouts"/>
        </line>
    </choices-outline>
    <choice id="default" title="Lisu Unicode Keyboard"/>
    <choice id="org.lisu.keyboard.layouts" visible="false" title="Lisu Keyboard Layouts">
        <pkg-ref id="org.lisu.keyboard.layouts"/>
    </choice>
    <pkg-ref id="org.lisu.keyboard.layouts" version="1.0" auth="root" onConclusion="none">component.pkg</pkg-ref>
</installer-gui-script>
EOF

echo "==> Building branded product archive"
productbuild --distribution "$BUILD/distribution.xml" \
             --resources "$RES" \
             --package-path "$BUILD" \
             --identifier org.lisu.keyboard.installer \
             --version 1.0 \
             "$ROOT/LisuUnicodeKeyboard.pkg"

echo "==> Result"
ls -lh "$ROOT/LisuUnicodeKeyboard.pkg"

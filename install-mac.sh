#!/bin/bash
set -eu
cd "$(dirname "$0")"
data="$HOME/Library/Application Support/AgentShelf"
app="$HOME/Applications/AgentShelf.app"
mkdir -p "$data" "$app/Contents/MacOS"
python3 -m venv "$data/env"
"$data/env/bin/python" -m pip install "pyobjc-framework-Cocoa>=11,<14" "pyobjc-framework-ApplicationServices>=11,<14"
cp float.py features.py monitor.py settings.py sources.py routing.py desktop.py "$data/"
cat > "$app/Contents/Info.plist" <<'END'
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
<key>CFBundleIdentifier</key><string>io.agentshelf.desktop</string>
<key>CFBundleName</key><string>AgentShelf</string>
<key>CFBundleExecutable</key><string>AgentShelf</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleVersion</key><string>1</string>
<key>LSUIElement</key><true/>
</dict></plist>
END
cat > "$app/Contents/MacOS/AgentShelf" <<'END'
#!/bin/bash
cd "$HOME/Library/Application Support/AgentShelf" || exit 1
exec ./env/bin/python -u float.py >> float.log 2>&1
END
chmod +x "$app/Contents/MacOS/AgentShelf"
open "$app"

#!/bin/bash
set -eu
cd "$(dirname "$0")"
data="$HOME/Library/Application Support/AgentPulse"
app="$HOME/Applications/AgentPulse.app"
mkdir -p "$data" "$app/Contents/MacOS"
python3 -m venv "$data/env"
"$data/env/bin/python" -m pip install "pyobjc-framework-Cocoa>=11,<14" "pyobjc-framework-ApplicationServices>=11,<14"
cp float.py features.py monitor.py settings.py sources.py routing.py desktop.py todos.py todo_editor.py "$data/"
cat > "$app/Contents/Info.plist" <<'END'
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
<key>CFBundleIdentifier</key><string>io.agentpulse.desktop</string>
<key>CFBundleName</key><string>AgentPulse</string>
<key>CFBundleExecutable</key><string>AgentPulse</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleVersion</key><string>1</string>
<key>LSUIElement</key><true/>
</dict></plist>
END
cat > "$app/Contents/MacOS/AgentPulse" <<'END'
#!/bin/bash
cd "$HOME/Library/Application Support/AgentPulse" || exit 1
exec ./env/bin/python -u float.py >> float.log 2>&1
END
chmod +x "$app/Contents/MacOS/AgentPulse"
open "$app"

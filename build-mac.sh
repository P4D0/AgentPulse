#!/bin/bash
set -eu
cd "$(dirname "$0")"
python3 -m PyInstaller --noconfirm --windowed --onedir --name AgentPulse \
  --osx-bundle-identifier io.agentpulse.desktop --hidden-import AppKit --hidden-import Foundation float.py
app=dist/AgentPulse.app
/usr/libexec/PlistBuddy -c 'Add :LSUIElement bool true' "$app/Contents/Info.plist"
/usr/libexec/PlistBuddy -c 'Set :CFBundleShortVersionString 0.4.0' "$app/Contents/Info.plist"
codesign --force --deep --sign - "$app"
codesign --verify --deep --strict "$app"
ditto -c -k --keepParent "$app" dist/AgentPulse-macOS-arm64.zip

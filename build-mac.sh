#!/bin/bash
set -eu
cd "$(dirname "$0")"
python3 -m PyInstaller --noconfirm --windowed --onedir --name AgentShelf \
  --osx-bundle-identifier io.agentshelf.desktop --hidden-import AppKit --hidden-import Foundation float.py
app=dist/AgentShelf.app
/usr/libexec/PlistBuddy -c 'Add :LSUIElement bool true' "$app/Contents/Info.plist"
/usr/libexec/PlistBuddy -c 'Set :CFBundleShortVersionString 0.3.0' "$app/Contents/Info.plist"
codesign --force --deep --sign - "$app"
codesign --verify --deep --strict "$app"
ditto -c -k --keepParent "$app" dist/AgentShelf-macOS-arm64.zip

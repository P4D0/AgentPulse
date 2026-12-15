from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

base = Path(__file__).parent
out = base.parent / "dist/agentpulse-editor.vsix"
out.parent.mkdir(exist_ok=True)
with ZipFile(out, "w", ZIP_DEFLATED) as z:
    z.writestr(
        "[Content_Types].xml",
        """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="json" ContentType="application/json"/><Default Extension="js" ContentType="application/javascript"/><Default Extension="vsixmanifest" ContentType="text/xml"/></Types>""",
    )
    z.writestr(
        "extension.vsixmanifest",
        """<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
<Metadata><Identity Language="en-US" Id="agentpulse-editor" Version="0.4.0" Publisher="agentpulse"/>
<DisplayName>AgentPulse – Conversation Editor</DisplayName><Description>Open local Codex tabs.</Description>
<Properties><Property Id="Microsoft.VisualStudio.Code.Engine" Value="^1.95.0"/></Properties></Metadata>
<Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation>
<Dependencies/><Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/></Assets></PackageManifest>""",
    )
    for f in ("package.json", "extension.js"):
        z.write(base / f, "extension/" + f)

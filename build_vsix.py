import json
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).parent
FILES = ["package.json", "extension.js", "README.md", "media/eye.svg"]

manifest = json.loads((ROOT / "package.json").read_text())
out = ROOT / f"{manifest['publisher']}.{manifest['name']}-{manifest['version']}.vsix"

vsixmanifest = f"""<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
	<Metadata>
		<Identity Language="en-US" Id="{manifest['name']}" Version="{manifest['version']}" Publisher="{manifest['publisher']}"/>
		<DisplayName>{manifest['displayName']}</DisplayName>
		<Description xml:space="preserve">{manifest['displayName']}</Description>
		<Categories>Other</Categories>
		<Properties>
			<Property Id="Microsoft.VisualStudio.Code.Engine" Value="{manifest['engines']['vscode']}"/>
		</Properties>
	</Metadata>
	<Installation>
		<InstallationTarget Id="Microsoft.VisualStudio.Code"/>
	</Installation>
	<Dependencies/>
	<Assets>
		<Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/>
	</Assets>
</PackageManifest>
"""

content_types = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
	<Default Extension=".json" ContentType="application/json"/>
	<Default Extension=".js" ContentType="application/javascript"/>
	<Default Extension=".vsixmanifest" ContentType="text/xml"/>
	<Default Extension=".svg" ContentType="image/svg+xml"/>
	<Default Extension=".md" ContentType="text/markdown"/>
</Types>
"""

with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as vsix:
	vsix.writestr("[Content_Types].xml", content_types)
	vsix.writestr("extension.vsixmanifest", vsixmanifest)
	for name in FILES:
		vsix.write(ROOT / name, f"extension/{name}")

print(out)

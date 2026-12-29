"""Build offline VSIXs from verified platform archives. Python 3.12+, no pip dependencies."""
from pathlib import Path
import hashlib
import json
import sys
import tarfile
import zipfile
import shutil
import urllib.request

HERE = Path(__file__).resolve().parent
CT = HERE.parent
OUT = CT.parents[1] / "_local" / "hypercurtain"
SDK = OUT / "sdk"
RELEASE = "https://github.com/BtbN/FFmpeg-Builds/releases/download/autobuild-2026-12-19-13-21/"
BUILD = "ffmpeg-N-130314-g0fdbea2f63-"
ARCHIVES = {
    "linux-x64": ("linux64-lgpl.tar.xz", "3fed44026542865f206184274483ace354886a6ef3efcf6196cba746688f5626"),
    "win32-x64": ("win64-lgpl.zip", "3dc3de7d251d38ad478b4d838a0d4884cf6f79364a5230995feba436cafb323d"),
}
TYPES = """<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="vsixmanifest" ContentType="text/xml"/>
<Default Extension="json" ContentType="application/json"/>
<Default Extension="js" ContentType="application/javascript"/>
<Default Extension="css" ContentType="text/css"/>
<Default Extension="txt" ContentType="text/plain"/>
<Default Extension="ct" ContentType="text/plain"/>
<Default Extension="ctp" ContentType="text/plain"/>
<Default Extension="ogg" ContentType="audio/ogg"/>
<Default Extension="webp" ContentType="image/webp"/>
<Default Extension="webm" ContentType="video/webm"/>
<Default Extension="exe" ContentType="application/octet-stream"/>
<Override PartName="/extension/bin/ffmpeg" ContentType="application/octet-stream"/>
<Override PartName="/extension/bin/ffprobe" ContentType="application/octet-stream"/>
</Types>"""


def package(platform):
    suffix, digest = ARCHIVES[platform]
    SDK.mkdir(parents=True, exist_ok=True)
    archive = SDK / (BUILD + suffix)
    if not archive.exists():
        urllib.request.urlretrieve(RELEASE + archive.name, archive)
    with archive.open("rb") as data:
        if hashlib.file_digest(data, "sha256").hexdigest() != digest:
            raise ValueError("FFmpeg archive checksum mismatch")
    windows = platform.startswith("win")
    manifest = json.loads((HERE / "package.json").read_text(encoding="utf8"))
    version = manifest["version"]
    xml = f"""<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
<Metadata><Identity Language="en-US" Id="hypercurtain" Version="{version}" Publisher="cwic" TargetPlatform="{platform}"/>
<DisplayName>HyperCurtain Multimedia Studio</DisplayName>
<Description xml:space="preserve">Offline CurtainTalk authoring and CWIC publishing.</Description>
<Categories>Other</Categories><Properties>
<Property Id="Microsoft.VisualStudio.Code.Engine" Value="^1.90.0"/>
<Property Id="Microsoft.VisualStudio.Code.ExtensionKind" Value="workspace"/>
<Property Id="Microsoft.VisualStudio.Code.ExecutesCode" Value="true"/>
</Properties></Metadata>
<Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation><Dependencies/>
<Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/></Assets>
</PackageManifest>"""
    dest = OUT / f"HyperCurtain-{version}-{platform}.vsix"
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=5) as zipout:
        zipout.writestr("[Content_Types].xml", TYPES)
        zipout.writestr("extension.vsixmanifest", xml)
        for file in ["extension.js", "syntax.json", "worker.js", "package.json"]:
            zipout.write(HERE / file, "extension/" + file)
        for mask in ["src/*.js", "studio/player.*", "studio/workbench.*", "examples/room/**/*", "examples/reference.ctp"]:
            for file in sorted(CT.glob(mask)):
                if file.is_file() and file.suffix in {".ct",".ctp",".js",".css",".ogg",".webp",".webm"}:
                    zipout.write(file, "extension/" + file.relative_to(CT).as_posix())
        notices = ("FFmpeg and FFprobe / GNU LGPL version 3 or later\n"
                   "Source https://github.com/FFmpeg/FFmpeg/tree/0fdbea2f63\n"
                   "Build recipes and dependencies https://github.com/BtbN/FFmpeg-Builds\n"
                   f"Binary origin {RELEASE}{archive.name}\nSHA256 {digest}\n"
                   "The tools run as independent executables. See bin/LICENSE.txt.\n")
        zipout.writestr("extension/THIRD-PARTY.txt", notices)
        opener = zipfile.ZipFile if windows else tarfile.open
        with opener(archive) as files:
            members = files.namelist() if windows else files.getnames()
            for name in ("LICENSE.txt", "ffmpeg", "ffprobe"):
                leaf = name + (".exe" if windows and name.startswith("ff") else "")
                member = next(item for item in members if item.endswith("/" + leaf))
                stream = files.open(member) if windows else files.extractfile(member)
                info = zipfile.ZipInfo("extension/bin/" + leaf)
                info.create_system = 3
                info.external_attr = (0o100755 if name.startswith("ff") else 0o100644) << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                with stream, zipout.open(info, "w") as target:
                    shutil.copyfileobj(stream, target, 1024 * 1024)
    print(dest, dest.stat().st_size, flush=True)


if __name__ == "__main__":
    for target in sys.argv[1:] or ["win32-x64", "linux-x64"]:
        package(target)

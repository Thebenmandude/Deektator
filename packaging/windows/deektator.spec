import os
from pathlib import Path

source = Path(os.environ["DEEKTATOR_PACKAGE_SOURCE"])
icon = source / "deektator" / "assets" / "deektator.ico"
analysis = Analysis(
    [str(Path(SPECPATH) / "entry.py")],
    pathex=[str(source)],
    datas=[(str(source / "whisper"), "whisper"), (str(icon), "deektator/assets")],
    hiddenimports=["pystray._win32"],
    excludes=["gi"],
)
# The portable bundle uses the standard x64 PortAudio library.
analysis.binaries = [
    entry
    for entry in analysis.binaries
    if not Path(entry[0]).name.startswith("libportaudio") or Path(entry[0]).name == "libportaudio64bit.dll"
]
modules = PYZ(analysis.pure)
desktop = EXE(
    modules, analysis.scripts, [], exclude_binaries=True, name="Deektator",
    console=False, icon=str(icon), version=os.environ["DEEKTATOR_VERSION_RESOURCE"], upx=False,
)
command = EXE(
    modules, analysis.scripts, [], exclude_binaries=True, name="deektator-cli",
    console=True, icon=str(icon), upx=False,
)
bundle = COLLECT(desktop, command, analysis.binaries, analysis.datas, name="Deektator", upx=False)

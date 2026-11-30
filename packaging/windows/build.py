"""Build a portable Windows release using the project runtime installer."""

import os
import platform
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from importlib.metadata import distribution
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from deektator.setup_windows import install_runtime


def write_version_resource(path, version):
    numbers = [int(part) for part in version.split(".")]
    if not 1 <= len(numbers) <= 4 or any(number < 0 or number > 65535 for number in numbers):
        raise ValueError("Windows release versions need one to four numbers from 0 to 65535.")
    numbers += [0] * (4 - len(numbers))
    path.write_text(
        "VSVersionInfo(\n"
        "  ffi=FixedFileInfo(\n"
        f"    filevers={tuple(numbers)}, prodvers={tuple(numbers)},\n"
        "    mask=0x3f, flags=0, OS=0x40004, fileType=0x1, subtype=0, date=(0, 0)),\n"
        "  kids=[StringFileInfo([StringTable('040904B0', [\n"
        "    StringStruct('FileDescription', 'Deektator'),\n"
        f"    StringStruct('FileVersion', {version!r}),\n"
        "    StringStruct('InternalName', 'Deektator'),\n"
        "    StringStruct('OriginalFilename', 'Deektator.exe'),\n"
        "    StringStruct('ProductName', 'Deektator'),\n"
        f"    StringStruct('ProductVersion', {version!r})\n"
        "  ])]), VarFileInfo([VarStruct('Translation', [1033, 1200])])])\n",
        encoding="utf-8",
    )


def copy_notices(destination):
    destination.mkdir()
    notices = {
        "Python.txt": f"https://raw.githubusercontent.com/python/cpython/v{platform.python_version()}/LICENSE",
        "whisper.cpp.txt": "https://raw.githubusercontent.com/ggml-org/whisper.cpp/v1.8.3/LICENSE",
        "Tcl.txt": "https://raw.githubusercontent.com/tcltk/tcl/core-8-6-14/license.terms",
        "Tk.txt": "https://raw.githubusercontent.com/tcltk/tk/core-8-6-14/license.terms",
        "PortAudio.txt": "https://raw.githubusercontent.com/PortAudio/portaudio/v19.7.0/LICENSE.txt",
    }
    for filename, url in notices.items():
        with urllib.request.urlopen(url, timeout=30) as response, (destination / filename).open("wb") as output:
            shutil.copyfileobj(response, output)

    for name in ("sounddevice", "cffi", "pycparser", "pyinstaller", "pystray", "pillow", "six"):
        package = distribution(name)
        for file in package.files or []:
            if file.name.lower().startswith(("license", "copying")) and file.locate().is_file():
                target = destination / name / file.name
                target.parent.mkdir(exist_ok=True)
                shutil.copyfile(file.locate(), target)


def main(version, output):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    root = ROOT
    with tempfile.TemporaryDirectory(prefix="deektator-package-") as directory:
        work = Path(directory)
        source = work / "source"
        shutil.copytree(root / "deektator", source / "deektator", ignore=shutil.ignore_patterns("__pycache__"))
        (source / "deektator" / "_release_version.py").write_text(f"VERSION = {version!r}\n", encoding="utf-8")
        version_resource = work / "version.txt"
        write_version_resource(version_resource, version)
        install_runtime(source / "whisper")
        subprocess.run(
            [
                sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
                "--distpath", str(work / "dist"), "--workpath", str(work / "build"),
                str(root / "packaging/windows/deektator.spec"),
            ],
            cwd=work,
            env={
                **os.environ, "PYTHONPATH": str(source),
                "DEEKTATOR_PACKAGE_SOURCE": str(source),
                "DEEKTATOR_VERSION_RESOURCE": str(version_resource),
            },
            check=True,
        )
        bundle = work / "dist" / "Deektator"
        shutil.copyfile(root / "README.md", bundle / "README.md")
        copy_notices(bundle / "Third-party licenses")
        shutil.make_archive(str(output / f"Deektator-{version}-windows-x64"), "zip", bundle.parent, bundle.name)


if __name__ == "__main__":
    main(*sys.argv[1:])

"""Manage Deektator's per-user Windows sign-in entry."""

import os
import subprocess
import sys
import winreg
from pathlib import Path


RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
VALUE_NAME = "Deektator"


def startup_command():
    if getattr(sys, "frozen", False):
        executable = Path(sys.executable)
        if not executable.is_file():
            raise FileNotFoundError(executable)
        command = subprocess.list2cmdline([str(executable)])
    else:
        launcher = Path(__file__).resolve().parents[1] / "run-deektator.vbs"
        if not launcher.is_file():
            raise FileNotFoundError(launcher)
        wscript = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "wscript.exe"
        command = subprocess.list2cmdline([str(wscript), str(launcher)])
    if len(command) > 260:
        raise ValueError("The Deektator path is too long for Windows startup. Move it to a shorter path.")
    return command


def current_startup_command():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_READ) as key:
            return winreg.QueryValueEx(key, VALUE_NAME)[0]
    except FileNotFoundError:
        return None


def set_startup_command(command):
    if command is None:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
                winreg.DeleteValue(key, VALUE_NAME)
        except FileNotFoundError:
            pass
    else:
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, VALUE_NAME, 0, winreg.REG_SZ, command)


def set_startup_enabled(enabled):
    set_startup_command(startup_command() if enabled else None)
